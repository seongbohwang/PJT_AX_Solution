<script setup>
import { computed, ref } from 'vue'
import ProductionScheduleAnalysis from './ProductionScheduleAnalysis.vue'

const props = defineProps({
  language: {
    type: String,
    required: true,
  },
})

const copyByLanguage = {
  ko: {
    title: '프롬프트 기반 생산 계획',
    description: '프롬프트를 입력하면 AI가 생산 계획을 제안합니다.',
    chatTitle: '생산 계획 요청',
    chatIntro: '생산 품목, 수량, 납기, 공정 순서 등 선택 항목에 없는 조건을 프롬프트에 작성해 주세요. 정보가 부족하면 AI가 확인 질문을 합니다.',
    requestHistoryTitle: '요청 기록',
    resultsTitle: '분석 결과',
    planReady: '계획 초안',
    needsInformation: '추가 정보 필요',
    metricsTitle: '핵심 지표',
    stepsTitle: '제안 일정',
    operationLabel: '공정',
    quantityLabel: '수량',
    equipmentLabel: '설비',
    timeLabel: '일정',
    noteLabel: '비고',
    assumptionsTitle: '전제 조건',
    risksTitle: '위험 및 주의사항',
    questionsTitle: '추가 확인',
    chatPlaceholder: '예: 내일 17시까지 모터 120개를 생산해야 해. 조립 후 검사하고, A-01 설비를 사용할 수 있어. 일정 계획을 작성해줘.',
    conditionHeading: '생산 조건 선택',
    conditionHint: '선택한 조건은 아래 프롬프트에 자동으로 포함됩니다. 선택하지 않은 조건은 프롬프트에 직접 작성해 주세요.',
    productionDateTime: '희망 생산 일시',
    productionType: '생산 종류',
    machineCount: '사용 가능한 기계 수',
    noSelection: '선택 안 함',
    productionTypes: [
      { value: 'assembly', label: '조립' },
      { value: 'machining', label: '가공' },
      { value: 'inspection', label: '검사' },
      { value: 'packaging', label: '포장' },
      { value: 'other', label: '기타' },
    ],
    selectedConditions: '선택한 생산 조건',
    additionalRequest: '요청 내용',
    promptTooLong: '선택한 조건을 포함한 요청이 너무 깁니다. 프롬프트를 줄여 주세요.',
    send: '생산 계획 생성',
    sending: '생산 계획을 작성하고 있습니다...',
    configurationError: '서버에서 LLM_PROVIDER, LLM_MODEL과 제공자에 맞는 API 키(LLM_API_KEY 또는 OPENAI_API_KEY)를 설정해야 AI 기능을 사용할 수 있습니다.',
    providerError: 'LLM 제공자 요청에 실패했습니다.',
    providerNotice: '동의 시 프롬프트와 대화가 설정된 LLM 제공자에게 전송됩니다. 개인정보·도면·영업비밀·비밀번호/API 키는 입력하지 마세요. 민감한 데이터는 승인된 사내·로컬 LLM을 사용하세요.',
    consentLabel: '안내를 읽었으며, 프롬프트와 대화 내용을 설정된 LLM 제공자에게 전송하는 데 동의합니다.',
    consentRequired: 'AI 요청 전에 데이터 전송 동의를 확인해 주세요.',
    privacyTitle: '데이터 보호 및 생산 주제 제한',
    privacyDetails: '서버는 이메일·전화번호·자격 증명과 비생산 질문을 차단합니다. 외부 제공자 전송 자체를 완전히 막을 수는 없으므로 민감정보는 입력하지 마세요.',
    csrfError: '요청 인증 정보를 가져오지 못했습니다.',
    requestError: '요청에 실패했습니다. 백엔드 서버와 LLM 설정을 확인해 주세요.',
    responseError: '서버 응답을 읽을 수 없습니다.',
  },
  en: {
    title: 'Prompt-based production planning',
    description: 'Enter a prompt and AI will suggest a production plan.',
    chatTitle: 'Production plan request',
    chatIntro: 'Add details not covered by the selections, such as product, quantity, due date, process sequence, and available equipment. The AI will ask follow-up questions if key information is missing.',
    requestHistoryTitle: 'Request history',
    resultsTitle: 'Analysis results',
    planReady: 'Plan draft',
    needsInformation: 'More information needed',
    metricsTitle: 'Key metrics',
    stepsTitle: 'Proposed schedule',
    operationLabel: 'Operation',
    quantityLabel: 'Quantity',
    equipmentLabel: 'Equipment',
    timeLabel: 'Timing',
    noteLabel: 'Notes',
    assumptionsTitle: 'Assumptions',
    risksTitle: 'Risks and checks',
    questionsTitle: 'Questions',
    chatPlaceholder: 'Example: Produce 120 motors by 5 PM tomorrow. Assemble, then inspect; machine A-01 is available. Create a schedule.',
    conditionHeading: 'Select production conditions',
    conditionHint: 'Selected conditions are added to your prompt automatically. Enter any other requirements in the prompt.',
    productionDateTime: 'Preferred production date and time',
    productionType: 'Production type',
    machineCount: 'Available machine count',
    noSelection: 'No selection',
    productionTypes: [
      { value: 'assembly', label: 'Assembly' },
      { value: 'machining', label: 'Machining' },
      { value: 'inspection', label: 'Inspection' },
      { value: 'packaging', label: 'Packaging' },
      { value: 'other', label: 'Other' },
    ],
    selectedConditions: 'Selected production conditions',
    additionalRequest: 'Request',
    promptTooLong: 'The request with selected conditions is too long. Shorten the prompt.',
    send: 'Generate production plan',
    sending: 'Preparing the production plan...',
    configurationError: 'Set LLM_PROVIDER, LLM_MODEL, and the provider API key (LLM_API_KEY or OPENAI_API_KEY) in the backend environment to use AI features.',
    providerError: 'The LLM provider request failed.',
    providerNotice: 'With your consent, your prompt and conversation are sent to the configured LLM provider. Do not enter personal data, drawings, trade secrets, passwords, or API keys. Use an approved company-hosted or local LLM for sensitive data.',
    consentLabel: 'I have read this notice and consent to sending my prompt and conversation to the configured LLM provider.',
    consentRequired: 'Confirm data-sharing consent before requesting AI.',
    privacyTitle: 'Data protection and production-only topics',
    privacyDetails: 'The server blocks emails, phone numbers, credentials, and unrelated questions. Sending to an external provider cannot be fully prevented, so do not enter sensitive data.',
    csrfError: 'Could not retrieve request authentication details.',
    requestError: 'The request failed. Check the backend server and LLM configuration.',
    responseError: 'The server response could not be read.',
  },
}

const copy = computed(() => copyByLanguage[props.language] || copyByLanguage.ko)
const machineCountOptions = Array.from({ length: 50 }, (_, index) => index + 1)
const chatDraft = ref('')
const chatMessages = ref([])
const userMessages = computed(() => chatMessages.value.filter((message) => message.role === 'user'))
const assistantMessages = computed(() => chatMessages.value.filter((message) => message.role === 'assistant'))
const latestAssistantMessage = computed(
  () => assistantMessages.value[assistantMessages.value.length - 1] || null,
)
const chatError = ref('')
const sending = ref(false)
const consentConfirmed = ref(false)
const productionDateTime = ref('')
const productionType = ref('')
const machineCount = ref('')

function getCookie(name) {
  const cookie = document.cookie
    .split('; ')
    .find((item) => item.startsWith(`${name}=`))
  return cookie ? decodeURIComponent(cookie.split('=')[1]) : ''
}

function apiErrorMessage(data) {
  if (!data || typeof data !== 'object') return copy.value.requestError
  if (data.code === 'llm_not_configured') return copy.value.configurationError
  if (data.code === 'llm_provider_error') {
    return `${copy.value.providerError} ${data.error || ''}`.trim()
  }
  if (typeof data.error === 'string') return data.error
  if (data.error && typeof data.error === 'object') {
    const messages = Object.values(data.error).flat(Infinity)
    if (messages.length) return messages.join(' ')
  }
  return copy.value.requestError
}

async function postJson(url, payload) {
  const csrfResponse = await fetch('/api/csrf/')
  if (!csrfResponse.ok) throw new Error(copy.value.csrfError)

  const response = await fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-CSRFToken': getCookie('csrftoken'),
    },
    body: JSON.stringify(payload),
  })
  const responseText = await response.text()
  let data
  try {
    data = JSON.parse(responseText)
  } catch (error) {
    if (error instanceof SyntaxError) throw new Error(copy.value.responseError)
    throw error
  }
  if (!response.ok) throw new Error(apiErrorMessage(data))
  return data
}

function displayError(error) {
  if (error instanceof TypeError) return copy.value.requestError
  return error instanceof Error ? error.message : copy.value.requestError
}

function buildPrompt(content) {
  const conditions = []
  if (productionDateTime.value) {
    conditions.push(`${copy.value.productionDateTime}: ${productionDateTime.value.replace('T', ' ')}`)
  }
  const selectedType = copy.value.productionTypes.find(
    (type) => type.value === productionType.value,
  )
  if (selectedType) conditions.push(`${copy.value.productionType}: ${selectedType.label}`)
  if (machineCount.value) conditions.push(`${copy.value.machineCount}: ${machineCount.value}`)
  if (conditions.length === 0) return content

  return `${copy.value.selectedConditions}:\n${conditions.map((condition) => `- ${condition}`).join('\n')}\n\n${copy.value.additionalRequest}: ${content}`
}

async function sendChat() {
  const content = chatDraft.value.trim()
  if (!content || sending.value) return
  if (!consentConfirmed.value) {
    chatError.value = copy.value.consentRequired
    return
  }
  const prompt = buildPrompt(content)
  if (prompt.length > 2000) {
    chatError.value = copy.value.promptTooLong
    return
  }

  const previousMessages = chatMessages.value
  const recentMessages = previousMessages.slice(-18)
  chatMessages.value = [...recentMessages, { role: 'user', content: prompt }]
  chatDraft.value = ''
  chatError.value = ''
  sending.value = true
  try {
    const response = await postJson('/api/production/chat/', {
      messages: chatMessages.value.map(({ role, content }) => ({ role, content })),
      data_sharing_consent: consentConfirmed.value,
      language: props.language,
    })
    chatMessages.value.push({
      role: 'assistant',
      content: response.answer,
      analysis: response.analysis,
    })
  } catch (error) {
    chatMessages.value = previousMessages
    chatError.value = displayError(error)
  } finally {
    sending.value = false
  }
}

</script>

<template>
  <section class="scheduler-workspace" :aria-label="copy.title">
    <ProductionScheduleAnalysis :language="language" />

    <header class="scheduler-heading">
      <h2>{{ copy.title }}</h2>
      <p>{{ copy.description }}</p>
    </header>

    <section class="planner-card planner-chat-card">
      <div class="planner-card-heading">
        <h3>{{ copy.chatTitle }}</h3>
      </div>
      <div class="planner-chat-layout">
        <div class="planner-request-column">
          <p class="planner-privacy-note">{{ copy.providerNotice }}</p>
          <details class="planner-privacy-details">
            <summary>{{ copy.privacyTitle }}</summary>
            <p>{{ copy.privacyDetails }}</p>
          </details>
          <label class="planner-consent">
            <input v-model="consentConfirmed" type="checkbox">
            <span>{{ copy.consentLabel }}</span>
          </label>
          <fieldset class="planner-production-options">
            <legend>{{ copy.conditionHeading }}</legend>
            <p>{{ copy.conditionHint }}</p>
            <div class="planner-production-options-grid">
              <label>
                {{ copy.productionDateTime }}
                <input v-model="productionDateTime" type="datetime-local">
              </label>
              <label>
                {{ copy.productionType }}
                <select v-model="productionType">
                  <option value="">{{ copy.noSelection }}</option>
                  <option v-for="type in copy.productionTypes" :key="type.value" :value="type.value">
                    {{ type.label }}
                  </option>
                </select>
              </label>
              <label>
                {{ copy.machineCount }}
                <select v-model="machineCount">
                  <option value="">{{ copy.noSelection }}</option>
                  <option v-for="count in machineCountOptions" :key="count" :value="count">
                    {{ count }}
                  </option>
                </select>
              </label>
            </div>
          </fieldset>
          <section class="planner-request-history" :aria-label="copy.requestHistoryTitle">
            <h4>{{ copy.requestHistoryTitle }}</h4>
            <p v-if="userMessages.length === 0" class="planner-chat-intro">{{ copy.chatIntro }}</p>
            <div
              v-for="(message, index) in userMessages"
              :key="index"
              class="planner-chat-message user"
            >{{ message.content }}</div>
          </section>
          <form class="planner-chat-form" @submit.prevent="sendChat">
            <textarea
              v-model="chatDraft"
              rows="4"
              maxlength="1800"
              :placeholder="copy.chatPlaceholder"
              :aria-label="copy.chatPlaceholder"
            ></textarea>
            <button class="planner-primary-button" type="submit" :disabled="sending || !chatDraft.trim()">
              {{ sending ? copy.sending : copy.send }}
            </button>
          </form>
          <p v-if="chatError" class="planner-error" role="alert">{{ chatError }}</p>
        </div>
        <section
          v-if="latestAssistantMessage || sending"
          class="planner-result-panel"
          :aria-label="copy.resultsTitle"
        >
          <h4>{{ copy.resultsTitle }}</h4>
          <div class="planner-result-messages" aria-live="polite">
            <template v-if="latestAssistantMessage && latestAssistantMessage.analysis">
              <div class="planner-analysis-dashboard">
                <header class="planner-analysis-summary">
                  <span
                    :class="[
                      'planner-analysis-status',
                      { 'needs-information': latestAssistantMessage.analysis.status === 'needs_info' },
                    ]"
                  >
                    {{ latestAssistantMessage.analysis.status === 'needs_info' ? copy.needsInformation : copy.planReady }}
                  </span>
                  <p>{{ latestAssistantMessage.analysis.summary }}</p>
                </header>

                <section
                  v-if="latestAssistantMessage.analysis.metrics.length"
                  class="planner-analysis-section"
                >
                  <h5>{{ copy.metricsTitle }}</h5>
                  <div class="planner-analysis-metrics">
                    <article
                      v-for="(metric, index) in latestAssistantMessage.analysis.metrics"
                      :key="index"
                      class="planner-analysis-metric"
                    >
                      <span>{{ metric.label }}</span>
                      <strong>{{ metric.value }}</strong>
                    </article>
                  </div>
                </section>

                <section
                  v-if="latestAssistantMessage.analysis.steps.length"
                  class="planner-analysis-section"
                >
                  <h5>{{ copy.stepsTitle }}</h5>
                  <div class="planner-analysis-steps">
                    <article
                      v-for="(step, index) in latestAssistantMessage.analysis.steps"
                      :key="index"
                      class="planner-analysis-step"
                    >
                      <div class="planner-analysis-step-heading">
                        <strong>{{ step.operation }}</strong>
                        <span v-if="step.quantity">{{ step.quantity }}</span>
                      </div>
                      <dl>
                        <div v-if="step.equipment">
                          <dt>{{ copy.equipmentLabel }}</dt>
                          <dd>{{ step.equipment }}</dd>
                        </div>
                        <div v-if="step.time">
                          <dt>{{ copy.timeLabel }}</dt>
                          <dd>{{ step.time }}</dd>
                        </div>
                        <div v-if="step.note">
                          <dt>{{ copy.noteLabel }}</dt>
                          <dd>{{ step.note }}</dd>
                        </div>
                      </dl>
                    </article>
                  </div>
                </section>

                <section
                  v-for="section in [
                    { title: copy.assumptionsTitle, items: latestAssistantMessage.analysis.assumptions },
                    { title: copy.risksTitle, items: latestAssistantMessage.analysis.risks },
                    { title: copy.questionsTitle, items: latestAssistantMessage.analysis.questions },
                  ]"
                  v-show="section.items.length"
                  :key="section.title"
                  class="planner-analysis-section"
                >
                  <h5>{{ section.title }}</h5>
                  <ul>
                    <li v-for="(item, index) in section.items" :key="index">{{ item }}</li>
                  </ul>
                </section>
              </div>
            </template>
            <p v-else-if="latestAssistantMessage" class="planner-chat-message assistant">
              {{ latestAssistantMessage.content }}
            </p>
            <p v-if="sending" class="planner-chat-loading" role="status">{{ copy.sending }}</p>
          </div>
        </section>
      </div>
    </section>

  </section>
</template>

<style scoped>
.scheduler-workspace {
  display: grid;
  gap: 18px;
  margin-top: 20px;
}

.scheduler-heading {
  min-width: 0;
  max-width: 100%;
}

.scheduler-heading h2,
.scheduler-heading p {
  min-width: 0;
  max-width: 100%;
  overflow-wrap: anywhere;
  word-break: keep-all;
}

.scheduler-heading h2 {
  margin: 0;
  color: #172033;
  font-size: 1.25rem;
}

.scheduler-heading p {
  margin: 6px 0 0;
  color: #5e6b80;
  line-height: 1.55;
}

.planner-card {
  min-width: 0;
  padding: 0;
  border: 0;
  border-radius: 0;
  background: transparent;
  box-shadow: none;
}

.planner-chat-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  align-items: stretch;
  gap: 16px;
  margin-top: 12px;
}

.planner-request-column {
  display: grid;
  align-content: start;
  gap: 12px;
  min-width: 0;
}

.planner-card-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.planner-card-heading h3 {
  margin: 0;
  color: #172033;
  font-size: 1.05rem;
}

.planner-privacy-note,
.planner-privacy-details,
.planner-chat-intro,
.planner-chat-loading {
  color: #536176;
  font-size: 0.9rem;
  line-height: 1.6;
}

.planner-privacy-note {
  margin: 0;
  overflow-wrap: anywhere;
  word-break: keep-all;
}

.planner-production-options {
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
  text-align: left;
}

.planner-production-options legend {
  display: block;
  width: 100%;
  margin: 0 0 4px;
  padding: 0;
  box-sizing: border-box;
  color: #344256;
  font-weight: 600;
  text-align: left;
}

.planner-production-options > p {
  margin: 0 0 12px;
  color: #536176;
  font-size: 0.88rem;
  line-height: 1.5;
}

.planner-production-options-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.planner-production-options-grid label {
  display: grid;
  align-content: start;
  gap: 6px;
  min-width: 0;
  color: #344256;
  font-size: 0.9rem;
  font-weight: 600;
}

.planner-production-options-grid input,
.planner-production-options-grid select {
  width: 100%;
  min-width: 0;
  min-height: 40px;
  padding: 8px;
  border: 1px solid #cbd4df;
  border-radius: 7px;
  background: #fff;
  color: #172033;
  font: inherit;
}

.planner-privacy-details summary {
  width: fit-content;
  color: #35445a;
  cursor: pointer;
  font-weight: 600;
}

.planner-privacy-details p {
  margin: 8px 0;
}

.planner-consent {
  display: flex;
  align-items: flex-start;
  gap: 9px;
  margin: 0;
  min-width: 0;
  color: #344256;
  font-size: 0.9rem;
  line-height: 1.5;
  overflow-wrap: anywhere;
  word-break: keep-all;
}

.planner-consent input {
  flex: 0 0 auto;
  margin-top: 3px;
  accent-color: #235db5;
}

.planner-request-history {
  min-width: 0;
  padding: 14px;
  border: 1px solid #e3e8ef;
  border-radius: 9px;
  background: #fff;
}

.planner-request-history {
  display: grid;
  align-content: start;
  gap: 10px;
  max-height: 280px;
  overflow-y: auto;
  padding: 0;
  border: 0;
  background: transparent;
}

.planner-request-history h4,
.planner-result-panel h4 {
  margin: 0;
  color: #172033;
  font-size: 0.95rem;
}

.planner-result-panel {
  position: sticky;
  top: 16px;
  display: grid;
  align-self: start;
  align-content: start;
  gap: 10px;
  min-width: 0;
}

.planner-result-messages {
  display: grid;
  align-content: start;
  gap: 10px;
  max-height: 680px;
  overflow-y: auto;
}

.planner-analysis-dashboard {
  display: grid;
  align-content: start;
  gap: 16px;
  min-width: 0;
  animation: planner-result-slide-in 420ms ease-out both;
}

.planner-analysis-summary {
  display: grid;
  justify-items: start;
  gap: 9px;
  padding: 14px;
  border-radius: 10px;
  background: #f3f6fb;
}

.planner-analysis-summary p {
  margin: 0;
  color: #253247;
  line-height: 1.6;
  overflow-wrap: anywhere;
}

.planner-analysis-status {
  display: inline-flex;
  align-items: center;
  min-height: 25px;
  padding: 3px 9px;
  border-radius: 999px;
  background: #e5f4ec;
  color: #17653a;
  font-size: 0.8rem;
  font-weight: 700;
}

.planner-analysis-status.needs-information {
  background: #fff3d8;
  color: #805400;
}

.planner-analysis-section {
  display: grid;
  gap: 9px;
  min-width: 0;
}

.planner-analysis-section h5 {
  margin: 0;
  color: #344256;
  font-size: 0.9rem;
}

.planner-analysis-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(112px, 1fr));
  gap: 9px;
}

.planner-analysis-metric {
  display: grid;
  align-content: start;
  gap: 6px;
  min-width: 0;
  padding: 12px;
  border-radius: 9px;
  background: #f7f9fc;
}

.planner-analysis-metric span {
  color: #536176;
  font-size: 0.82rem;
  overflow-wrap: anywhere;
}

.planner-analysis-metric strong {
  color: #172033;
  font-size: 1rem;
  overflow-wrap: anywhere;
}

.planner-analysis-steps {
  display: grid;
  gap: 8px;
}

.planner-analysis-step {
  display: grid;
  gap: 8px;
  min-width: 0;
  padding: 12px;
  border-radius: 9px;
  background: #f7f9fc;
}

.planner-analysis-step-heading {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  color: #172033;
}

.planner-analysis-step-heading span {
  color: #235db5;
  font-size: 0.88rem;
  font-weight: 600;
  text-align: right;
}

.planner-analysis-step dl {
  display: grid;
  gap: 6px;
  margin: 0;
}

.planner-analysis-step dl > div {
  display: grid;
  grid-template-columns: minmax(64px, auto) minmax(0, 1fr);
  gap: 8px;
  font-size: 0.86rem;
  line-height: 1.5;
}

.planner-analysis-step dt {
  color: #536176;
}

.planner-analysis-step dd {
  min-width: 0;
  margin: 0;
  color: #253247;
  overflow-wrap: anywhere;
}

.planner-analysis-section ul {
  display: grid;
  gap: 6px;
  margin: 0;
  padding-left: 20px;
  color: #344256;
  line-height: 1.55;
}

.planner-chat-intro,
.planner-chat-loading {
  margin: 0;
}

.planner-chat-message {
  width: fit-content;
  max-width: min(90%, 850px);
  padding: 11px 14px;
  border-radius: 10px;
  color: #253247;
  line-height: 1.6;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  word-break: keep-all;
}

.planner-chat-message.user {
  justify-self: end;
  background: #e8f0ff;
}

.planner-chat-message.assistant {
  width: 100%;
  max-width: none;
  padding: 0;
  border: 0;
  border-radius: 0;
  background: transparent;
  animation: planner-result-slide-in 420ms ease-out both;
}

@keyframes planner-result-slide-in {
  from {
    opacity: 0;
    transform: translateX(24px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.planner-chat-form {
  display: grid;
  justify-items: end;
  gap: 10px;
  margin-top: 0;
}

.planner-chat-form textarea {
  width: 100%;
  min-height: 96px;
  padding: 12px;
  resize: vertical;
  border: 1px solid #cbd4df;
  border-radius: 8px;
  color: #172033;
  font: inherit;
  line-height: 1.5;
}

.planner-chat-form textarea:focus {
  border-color: #235db5;
  outline: 3px solid rgb(35 93 181 / 14%);
}

.planner-primary-button {
  min-height: 40px;
  padding: 8px 14px;
  border-radius: 7px;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

.planner-primary-button {
  border: 1px solid #235db5;
  background: #235db5;
  color: #fff;
}

.planner-primary-button:disabled {
  cursor: not-allowed;
  opacity: 0.55;
}

.planner-error {
  margin: 12px 0 0;
  color: #a4262c;
  font-size: 0.9rem;
}

@media (max-width: 600px) {
  .planner-card {
    padding: 15px;
  }

  .planner-chat-message {
    max-width: 100%;
  }

  .planner-card-heading {
    align-items: flex-start;
  }
}

@media (max-width: 900px) {
  .planner-production-options-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 560px) {
  .planner-chat-layout {
    grid-template-columns: 1fr;
  }

  .planner-result-panel {
    position: static;
  }
}

@media (prefers-reduced-motion: reduce) {
  .planner-chat-message.assistant,
  .planner-analysis-dashboard {
    animation: none;
  }
}

</style>
