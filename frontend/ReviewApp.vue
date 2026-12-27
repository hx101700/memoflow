<script setup lang="ts">
import { computed, h, nextTick, onMounted, onUnmounted, ref, watch } from "vue";
import { ElAlert, ElButton, ElDialog, ElConfigProvider, ElIcon, ElInput, ElMessage, ElOption, ElScrollbar, ElSelect, ElSlider, ElSwitch, ElText } from "element-plus";
import { Check, Download, User } from "@element-plus/icons-vue";
import en from "element-plus/es/locale/lang/en";
import zhCn from "element-plus/es/locale/lang/zh-cn";
import { durationText, localize, type Translate } from "./i18n";
import { usePreferences } from "./preferences";
import { useReview } from "./useReview";
import { createSentenceLocator } from "./review";
import type { ErrorDetail, Language, ReviewApi, ReviewSentence as Sentence } from "./types";
import AppHeader from "./components/AppHeader.vue";
import ReviewSentence from "./components/ReviewSentence.vue";

const props = defineProps<{ connect: (language: () => Language, t: Translate) => ReviewApi }>();
const { language, theme, t } = usePreferences("reviewTitlePage");
const review = useReview(props.connect(() => language.value, t), t);
const { document: draft, error, saveError, conflict, connectionError, saving, operation, dirtyCount, modifiedIndices, editable } = review;
const locale = computed(() => language.value === "en" ? en : zhCn);
const audio = ref<HTMLAudioElement>();
const playerKey = ref(0);
const audioReady = ref(false);
const playing = ref(false);
const position = ref(0);
const scrubPosition = ref<number | null>(null);
const duration = ref(0);
const rate = ref(1);
const follow = ref(true);
const namesOpen = ref(false);
const speakerScroll = ref<InstanceType<typeof ElScrollbar>>();
const speakerList = ref<HTMLDivElement>();
const currentIndex = ref<number | null>(null);
const sentenceAt = computed(() => createSentenceLocator(draft.value?.sentences ?? []));
let lastModifiedIndex = 0;
const audioError = ref<"reviewAudioUnsupported" | "reviewAudioNetwork" | "reviewPlayBlocked" | null>(null);
let stopAt: number | null = null;
let prepared = false;
let frame = 0;
let stopTimer: ReturnType<typeof setTimeout> | undefined;
const audioUrl = computed(() => `/api/review/audio?v=${playerKey.value}`);
const displayedPosition = computed(() => scrubPosition.value ?? position.value);
const audioProblem = computed(() => audioError.value ? t(audioError.value) : draft.value?.audio.error ? localize(draft.value.audio.error, language.value) : t("reviewAudioMissing"));
const playable = computed(() => Boolean(draft.value?.audio.available && !draft.value.closed && !audioError.value));
const audioUnavailable = computed(() => Boolean(draft.value && (!draft.value.audio.available || audioError.value)));
// 所有结果共用同一提示区域，错误优先于音频和导出信息。
const notice = computed<{ type: "error" | "warning" | "info"; text: string; details?: ErrorDetail[]; action?: "retry" | "audio" } | null>(() => {
  if (saveError.value) return { type: "error", text: saveError.value.describe(language.value), action: conflict.value ? undefined : "retry" };
  if (connectionError.value) return { type: "info", text: t("connectionRestoring") };
  if (error.value) return { type: "error", text: error.value.describe(language.value), details: error.value.details,
    action: audioUnavailable.value && !conflict.value ? "audio" : undefined };
  if (operation.value === "prepare") return { type: "info", text: t("reviewAudioPreparing") };
  if (audioUnavailable.value) return { type: "warning", text: audioProblem.value, action: "audio" };
  return draft.value ? null : { type: "info", text: t("loading") };
});

// 单独显示扩展名，长录音名截断时仍能看见文件格式。
const recording = computed(() => {
  const name = draft.value?.source_name ?? "";
  const dot = name.lastIndexOf(".");
  return dot > 0 ? { stem: name.slice(0, dot), extension: name.slice(dot) } : { stem: name, extension: "" };
});

// 页首显示校对稿的保存进度，错误交由统一提示区显示。
const pendingSave = computed(() => saving.value || dirtyCount.value > 0);

// 本次三格式导出完成后显示一次成功提示。
async function exportDocuments(): Promise<void> {
  const delivery = await review.exportDocuments();
  if (delivery?.status === "COMPLETE") ElMessage.success({ message: () => h("span", t("reviewExported")) });
}

// 定位页首标题，保持两个页面一致的品牌导航。
function focusTitle(): void { window.document.getElementById("page-title")?.focus(); window.scrollTo({ top: 0 }); }

// 新增后滚动到列表末尾并定位名称输入，保留弹窗底部操作的位置。
async function addSpeaker(): Promise<void> {
  if (!editable.value) return;
  review.addSpeaker();
  await nextTick();
  speakerScroll.value?.setScrollTop(speakerList.value?.scrollHeight ?? 0);
  speakerList.value?.querySelector<HTMLInputElement>("label:last-child input")?.focus({ preventScroll: true });
}

// 按原句顺序循环定位改动，暂停回听并把焦点交给目标正文，便于直接校对。
async function nextModification(): Promise<void> {
  const indices = [...modifiedIndices.value].sort((a, b) => a - b);
  const index = indices.find(value => value > lastModifiedIndex) ?? indices[0];
  if (!index) return;
  audio.value?.pause();
  lastModifiedIndex = index;
  const row = window.document.getElementById(`review-sentence-${index}`);
  row?.querySelector<HTMLElement>(".review-paragraph")?.focus({ preventScroll: true });
  await nextTick();
  row?.scrollIntoView({ block: "center" });
}

// 检查当前是否正在编辑，播放跟随不能移动正在输入的行。
function isEditing(): boolean { return Boolean(window.document.activeElement?.closest(".review-text-editor, .review-speaker-picker, .review-speaker-list")); }

// 连续播放按时间定位，单句回听及暂停后保留用户点选的句子。
function updatePosition(): void {
  const element = audio.value;
  if (!element) return;
  if (stopAt !== null && element.currentTime >= stopAt) {
    const end = stopAt;
    element.pause();
    element.currentTime = end;
    stopAt = null;
    position.value = end;
    return;
  }
  position.value = element.currentTime;
  if (!element.paused && stopAt === null) currentIndex.value = sentenceAt.value(position.value * 1000);
}

// 用浏览器时钟与短定时器共同控制单句结束，隐藏页面也不会继续整段播放。
function scheduleStop(): void {
  clearTimeout(stopTimer);
  const element = audio.value;
  if (!element || element.paused || stopAt === null) return;
  stopTimer = setTimeout(() => { updatePosition(); scheduleStop(); }, Math.max(10, (stopAt - element.currentTime) * 1000 / element.playbackRate));
}

// 播放时逐帧更新高亮和进度，暂停时取消页面时钟。
function tick(): void {
  updatePosition();
  if (audio.value && !audio.value.paused) frame = requestAnimationFrame(tick);
}

// 同步原生播放器的实际播放状态。
function onPlay(): void { playing.value = true; cancelAnimationFrame(frame); tick(); scheduleStop(); }

// 暂停后停止时钟并保留当前位置。
function onPause(): void { playing.value = false; cancelAnimationFrame(frame); clearTimeout(stopTimer); }

// 加载媒体元信息并恢复倍速。
function loaded(): void {
  if (!audio.value) return;
  duration.value = Number.isFinite(audio.value.duration) ? audio.value.duration : 0;
  audio.value.playbackRate = rate.value;
  audioReady.value = true;
}

// 开始播放，浏览器拒绝播放时显示可恢复说明。
async function play(): Promise<void> {
  if (!playable.value || !audio.value) return;
  try { await audio.value.play(); }
  catch (reason) {
    if (reason instanceof DOMException && reason.name === "NotSupportedError") await mediaFailed(true);
    else if (!(reason instanceof DOMException && reason.name === "AbortError")) audioError.value = "reviewPlayBlocked";
  }
}

// 回听所选句子的完整片段，到该句结束时间暂停。
async function playSentence(sentence: Sentence): Promise<void> {
  if (!playable.value || !audio.value) return;
  audio.value.pause();
  currentIndex.value = sentence.index;
  audio.value.currentTime = sentence.begin_ms / 1000;
  position.value = audio.value.currentTime;
  stopAt = sentence.end_ms / 1000;
  await play();
}

// 底部播放器从当前位置连续播放，暂停后保留位置。
async function togglePlay(): Promise<void> {
  const element = audio.value;
  if (!element) return;
  if (!element.paused) { element.pause(); return; }
  stopAt = null;
  await play();
}

// 拖动时只更新滑块预览，避免播放时钟把用户的拖动位置拉回。
function previewSeek(value: number | number[]): void {
  if (!Array.isArray(value)) scrubPosition.value = value;
}

// 用户释放滑块或点击快进后跳转；暂停时也立即定位并高亮对应句子。
function seek(value: number | number[]): void {
  if (!audio.value || Array.isArray(value)) return;
  audio.value.currentTime = Math.max(0, Math.min(duration.value, value));
  position.value = audio.value.currentTime;
  scrubPosition.value = null;
  stopAt = null;
  clearTimeout(stopTimer);
  currentIndex.value = sentenceAt.value(position.value * 1000);
}

// 仅在浏览器明确不支持或解码失败时请求一次播放副本，网络失败不会自动转换。
async function mediaFailed(unsupported = false): Promise<void> {
  const code = unsupported ? 4 : audio.value?.error?.code;
  audioReady.value = false;
  onPause();
  if ((code === 3 || code === 4) && !prepared && draft.value?.audio.kind !== "preview") {
    // 浏览器也会把404等加载失败报告为不支持；先核对同一音频端点可读，避免网络故障触发转码。
    try {
      const response = await fetch(audioUrl.value, { method: "HEAD", credentials: "same-origin", cache: "no-store" });
      if (!response.ok) { audioError.value = "reviewAudioNetwork"; return; }
    } catch { audioError.value = "reviewAudioNetwork"; return; }
    prepared = true;
    if (await review.prepareAudio()) { reloadAudio(); return; }
  }
  audioError.value = code === 3 || code === 4 ? "reviewAudioUnsupported" : "reviewAudioNetwork";
}

// 更新音频地址以重新加载已绑定原文件或复用的播放副本。
function reloadAudio(): void {
  audioError.value = null;
  audioReady.value = false;
  position.value = 0;
  scrubPosition.value = null;
  currentIndex.value = null;
  stopAt = null;
  playerKey.value += 1;
}

// 保存修改并选择录音，成功后重新加载播放器。
async function selectAudio(): Promise<void> {
  audio.value?.pause();
  if (await review.selectAudio()) { prepared = false; reloadAudio(); }
}

// 未保存或保存中离开时使用浏览器标准提示，防止静默丢失输入。
function beforeUnload(event: BeforeUnloadEvent): void {
  if (dirtyCount.value || saving.value) { event.preventDefault(); event.returnValue = ""; }
}

watch([currentIndex, follow], async ([index, enabled]) => {
  if (!enabled || isEditing() || index === null) return;
  await nextTick();
  if (!isEditing()) window.document.getElementById(`review-sentence-${index}`)?.scrollIntoView({ block: "nearest" });
});
watch(rate, value => { if (audio.value) audio.value.playbackRate = value; scheduleStop(); });
// 离页仅关闭在场连接，让服务端宽限期覆盖刷新与短暂导航。
function pageHidden(): void { audio.value?.pause(); review.suspendPresence(); }

// 从浏览器往返缓存恢复时重新登记在场，不重建草稿或覆盖未保存输入。
function pageShown(event: PageTransitionEvent): void { if (event.persisted) review.resumePresence(); }

onMounted(() => {
  window.addEventListener("beforeunload", beforeUnload);
  window.addEventListener("pagehide", pageHidden);
  window.addEventListener("pageshow", pageShown);
  void review.start();
});
onUnmounted(() => {
  audio.value?.pause(); cancelAnimationFrame(frame); clearTimeout(stopTimer); review.dispose();
  window.removeEventListener("beforeunload", beforeUnload);
  window.removeEventListener("pagehide", pageHidden);
  window.removeEventListener("pageshow", pageShown);
});
</script>

<template>
  <ElConfigProvider :locale="locale" size="default">
    <div class="review-layout">
      <AppHeader v-model:language="language" v-model:theme="theme" :version="draft?.skill_version" :t="t" @home="focusTitle" />
      <main class="page-shell review-page" :class="{ 'is-playing': playing }">
        <div class="review-heading">
          <div class="review-title">
            <h1 id="page-title" tabindex="-1" :title="t('reviewTitlePage')">{{ t('reviewTitlePage') }}</h1>
            <ElText v-if="draft && !draft.closed && !saveError" id="review-save-state" size="small" aria-live="polite">
              <ElIcon v-if="!pendingSave" aria-hidden="true"><Check /></ElIcon>
              {{ t(pendingSave ? 'reviewSaving' : 'reviewSaved') }}
            </ElText>
          </div>
          <div v-if="draft && !draft.closed" class="review-header-buttons">
            <ElButton class="speaker-names" text :icon="User" :disabled="!editable" :title="t('reviewSpeakers')" :aria-label="t('reviewSpeakers')" @click="namesOpen = true">
              <span>{{ t('reviewSpeakers') }}</span>
            </ElButton>
            <ElButton type="primary" :icon="Download" :disabled="!editable || Boolean(saveError)" :loading="operation === 'export'" @click="exportDocuments">{{ t('reviewExport') }}</ElButton>
          </div>
        </div>
        <div v-if="notice" id="review-notice" class="review-notice" role="status" aria-live="polite">
          <ElAlert :title="notice.text" :type="notice.type" :closable="false" show-icon>
            <span v-for="(detail, index) in notice.details" :key="index">
              <br v-if="index" /><strong v-if="detail.field">{{ detail.field }} · </strong>{{ localize(detail.message, language) }}
            </span>
            <ElButton v-if="notice.action === 'retry'" :loading="saving" @click="review.retry">{{ t('reviewRetry') }}</ElButton>
            <ElButton v-else-if="notice.action === 'audio'" :disabled="!editable || saving" @click="selectAudio">{{ t('reviewAudioSelect') }}</ElButton>
          </ElAlert>
        </div>
        <template v-if="draft && !draft.closed">
          <!-- 播放进度逐帧更新；句子内容与姓名由各行直接响应，列表只在这些显示条件变化时更新。 -->
          <div class="review-reading-frame" v-memo="[draft, language, editable, playable, audioReady, currentIndex]">
            <div class="review-reading-list" :aria-label="t('reviewText')">
              <ReviewSentence v-for="sentence in draft.sentences" :key="sentence.index" :sentence="sentence" :speakers="draft.speakers"
                :disabled="!editable" :playable="playable && audioReady" :current="currentIndex === sentence.index" :t="t"
                @text="review.changeSentence(sentence.index, { text: $event })" @speaker="review.changeSentence(sentence.index, { speaker_id: $event })"
                @reset="review.resetSentence(sentence.index)" @play="playSentence(sentence)" @blur="review.flush" />
            </div>
          </div>
          <section class="review-toolbar" :aria-label="t('reviewProgress')">
            <audio v-if="draft.audio.available" :key="playerKey" ref="audio" :src="audioUrl" preload="metadata" @loadedmetadata="loaded" @error="mediaFailed()" @play="onPlay" @pause="onPause" @timeupdate="updatePosition" @ended="onPause" />
            <div class="review-file">
              <span class="recording-name" :title="draft.source_name"><span>{{ recording.stem }}</span>{{ recording.extension }}</span>
              <span class="review-clock">{{ durationText(displayedPosition) }} / {{ durationText(duration) }}</span>
            </div>
            <div class="review-progress">
              <ElSlider :model-value="displayedPosition" :max="duration || 1" :step="0.01" :show-tooltip="false" :disabled="!playable || !audioReady" :aria-label="t('reviewProgress')" @input="previewSeek" @change="seek" />
            </div>
            <div class="review-player-controls">
              <ElButton class="review-play-toggle" type="primary" :disabled="!playable || !audioReady" :aria-label="t(playing ? 'reviewPause' : 'reviewPlay')" @click="togglePlay">
                <ElIcon :size="18" aria-hidden="true"><svg viewBox="0 0 24 24" fill="currentColor"><template v-if="playing"><rect x="6" y="5" width="4" height="14" /><rect x="14" y="5" width="4" height="14" /></template><path v-else d="M8 5l11 7-11 7z" /></svg></ElIcon>
              </ElButton>
              <ElButton class="review-skip" :disabled="!playable || !audioReady" :aria-label="t('reviewBack')" @click="seek(position - 5)">−5s</ElButton>
              <ElButton class="review-skip" :disabled="!playable || !audioReady" :aria-label="t('reviewForward')" @click="seek(position + 5)">+5s</ElButton>
              <ElSelect v-model="rate" :aria-label="t('reviewSpeed')" class="review-speed"><ElOption v-for="speed in [0.5, 0.75, 1, 1.25, 1.5, 2]" :key="speed" :value="speed" :label="`${speed}×`" /></ElSelect>
              <div class="review-navigation">
                <ElSwitch v-model="follow" :active-text="t('reviewFollow')" :aria-label="t('reviewFollow')" />
                <ElButton :disabled="!modifiedIndices.size || Boolean(operation)" @click="nextModification">{{ t('reviewNextModified') }}</ElButton>
              </div>
            </div>
          </section>
          <ElDialog v-model="namesOpen" :title="t('reviewSpeakers')" width="min(560px, calc(100vw - 32px))" align-center @closed="review.flush">
            <p class="helper">{{ t('reviewRenameHint') }}</p>
            <ElScrollbar ref="speakerScroll" class="review-speaker-scroll" max-height="min(360px, 50vh)">
              <div ref="speakerList" class="review-speaker-list"><label v-for="speaker in draft.speakers" :key="speaker.id">{{ t('reviewSpeakerName', { id: speaker.id }) }}<ElInput :model-value="speaker.name" :placeholder="t('reviewSpeakerName', { id: speaker.id })" :readonly="!editable" @update:model-value="review.renameSpeaker(speaker.id, $event)" @blur="review.flush" /></label></div>
            </ElScrollbar>
            <template #footer><ElButton :disabled="!editable" @click="addSpeaker">{{ t('reviewAddSpeaker') }}</ElButton><ElButton type="primary" @click="namesOpen = false">{{ t('reviewDone') }}</ElButton></template>
          </ElDialog>
        </template>
      </main>
    </div>
  </ElConfigProvider>
</template>
