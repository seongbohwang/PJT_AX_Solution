<script setup>
// 재무 분석 패널 틀: 제목, 데이터 표시, 무엇을 보는지, AI 해설. 본문(입력·판단·그래프)은 slot으로 받는다.
defineProps({
  analysis: { type: Object, required: true },
  years: { type: Array, required: true },
  t: { type: Function, required: true },
  insight: { type: Object, default: null },
  label: { type: String, default: '' }, // 데이터 표시를 바꿀 때(예: 실제 주가)
})
</script>

<template>
  <section :id="`fx-${analysis.key}`" class="panel" tabindex="-1" :aria-labelledby="`fx-${analysis.key}-title`">
    <header>
      <h4 :id="`fx-${analysis.key}-title`">{{ t('analysisNames')[analysis.key] }}</h4>
      <p class="sample">{{ label || `${years[0]}~${years.at(-1)} · ${t('virtualData')}` }}</p>
    </header>
    <p class="lead">{{ t('analysisLeads')[analysis.key] }}</p>
    <p v-if="insight" :class="['ai', insight.level]">
      <strong>AI · {{ t('levels')[insight.level] ?? insight.level }}</strong>{{ insight.comment }}
    </p>
    <slot />
  </section>
</template>

<style scoped>
.panel {
  padding: 22px;
  border: 1px solid var(--line);
  border-radius: 14px;
  background: #0b0d10;
  scroll-margin-top: 90px;
}
.panel:focus { outline: none; }
header { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 4px 12px; }
h4 { margin: 0; color: #fff; font-size: 19px; }
.sample { margin: 0; color: var(--muted); font-size: 12px; }
.lead { margin: 6px 0 0; color: var(--muted); font-size: 13px; line-height: 1.6; }
.ai {
  margin: 12px 0 0;
  padding: 10px 12px;
  border-left: 3px solid var(--good);
  border-radius: 6px;
  background: #ffffff08;
  color: rgba(255, 255, 255, 0.86);
  font-size: 13px;
  line-height: 1.6;
}
.ai.caution { border-color: var(--caution); }
.ai.neutral { border-color: rgba(255, 255, 255, 0.4); }
.ai strong { margin-right: 8px; color: #fff; }
</style>
