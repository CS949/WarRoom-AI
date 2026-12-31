<script setup>

import { ref, computed } from "vue";
import axios from "axios";
import MarkdownIt from "markdown-it";

import Navbar from "../components/Navbar.vue";
import Footer from "../components/Footer.vue";
import TurnstileWidget from "../components/TurnstileWidget.vue";

const md = new MarkdownIt({
  html: false,
  linkify: true,
  breaks: true
});

// Prevent AI-generated Markdown images from making external requests.
md.renderer.rules.image = (tokens, index) =>
  md.utils.escapeHtml(tokens[index].content || "[Image omitted]");

const MAX_DECISION_LENGTH = 2000;
const SCORING_METHOD = "pairwise_stance_v2";
const EXPECTED_AGENT_COUNT = 8;

const STANCE_OPTIONS = [
  { key: "PROCEED", label: "Proceed", color: "bg-green-600", badge: "bg-green-100 text-green-800 dark:bg-green-950 dark:text-green-300", icon: "✓" },
  { key: "CONDITIONAL", label: "Conditional", color: "bg-amber-500", badge: "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300", icon: "⚠" },
  { key: "DO NOT PROCEED", label: "Do Not Proceed", color: "bg-red-600", badge: "bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-300", icon: "✕" },
  { key: "INSUFFICIENT INFORMATION", label: "Insufficient Information", color: "bg-slate-500", badge: "bg-slate-200 text-slate-800 dark:bg-slate-800 dark:text-slate-200", icon: "?" },
  { key: "UNKNOWN", label: "Unknown / Missing", color: "bg-slate-400", badge: "bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-300", icon: "—" }
];

const emptySummary = () => Object.fromEntries(
  STANCE_OPTIONS.map(({ key }) => [key, 0])
);

const decision = ref("");

const loading = ref(false);

const agents = ref([]);

const moderator = ref("");

const consensusScore = ref(null);

const conflictScore = ref(null);
const agentStances = ref({});
const stanceSummary = ref(emptySummary());
const agentCount = ref(0);
const scoringMethod = ref("");
const scoringAvailable = ref(false);
const analyzedDecision = ref("");

const knownStanceCount = computed(() =>
  agentCount.value - stanceSummary.value.UNKNOWN
);

const stanceCards = computed(() => STANCE_OPTIONS.map(option => ({
  ...option,
  count: stanceSummary.value[option.key],
  percentage: agentCount.value
    ? (stanceSummary.value[option.key] / agentCount.value) * 100
    : 0
})).filter(option => option.key !== "UNKNOWN" || option.count > 0));

const getStanceDetails = (name) =>
  STANCE_OPTIONS.find(option => option.key === agentStances.value[name])
  || STANCE_OPTIONS[4];

const isValidScore = (score) =>
  Number.isInteger(score) && score >= 0 && score <= 100;

// Use explicit server-returned stances, never infer votes from prose.
const applyScoringMetadata = (data) => {
  agentCount.value = agents.value.length;
  scoringMethod.value = typeof data.scoring_method === "string"
    ? data.scoring_method : "";

  const summary = emptySummary();
  const positions = Object.create(null);

  for (const [name] of agents.value) {
    const candidate = data.agent_stances?.[name];
    const stance = STANCE_OPTIONS.some(option => option.key === candidate)
      ? candidate : "UNKNOWN";
    positions[name] = stance;
    summary[stance] += 1;
  }

  agentStances.value = positions;
  // Check the API's aggregate summary against its individual positions.
  const summaryMatches = STANCE_OPTIONS.every(({ key }) =>
    data.stance_summary?.[key] === summary[key]
  );
  stanceSummary.value = summaryMatches ? { ...data.stance_summary } : summary;

  scoringAvailable.value =
    scoringMethod.value === SCORING_METHOD &&
    data.scoring_available === true &&
    agentCount.value === EXPECTED_AGENT_COUNT &&
    data.agent_count === agentCount.value &&
    summary.UNKNOWN === 0 &&
    summaryMatches &&
    isValidScore(data.consensus_score) &&
    isValidScore(data.conflict_score) &&
    data.consensus_score + data.conflict_score === 100;

  consensusScore.value = scoringAvailable.value ? data.consensus_score : null;
  conflictScore.value = scoringAvailable.value ? data.conflict_score : null;
};

// Cloudflare Turnstile

const turnstileToken = ref("");

const turnstileWidget = ref(null);

const analysisError = ref("");

// Voice input

const startVoiceInput = () => {

  const SpeechRecognition =
    window.SpeechRecognition ||
    window.webkitSpeechRecognition;

  if (!SpeechRecognition) {

    alert(
      "Speech recognition is not supported."
    );

    return;

  }

  const recognition =
    new SpeechRecognition();

  recognition.lang = "en-US";

  recognition.continuous = false;

  recognition.interimResults = false;

  recognition.onresult = (event) => {

    decision.value =
      event.results[0][0].transcript;

  };

  recognition.onerror = () => {

    analysisError.value =
      "Voice input failed. Please try again or type your decision.";

  };

  recognition.start();

};

// Analyze business decision

const analyzeDecision = async () => {

  if (loading.value) {

    return;

  }

  analysisError.value = "";

  const cleanedDecision =
    decision.value.trim();

  // Validate decision

  if (!cleanedDecision) {

    analysisError.value =
      "Please enter a decision.";

    return;

  }

  if (
    cleanedDecision.length >
    MAX_DECISION_LENGTH
  ) {

    analysisError.value =
      `Decision must not exceed ${MAX_DECISION_LENGTH} characters.`;

    return;

  }

  // Validate Turnstile token

  if (!turnstileToken.value) {

    analysisError.value =
      "Please complete the security verification.";

    return;

  }

  try {

    loading.value = true;

    // Clear previous analysis results

    agents.value = [];

    moderator.value = "";

    consensusScore.value = null;

    conflictScore.value = null;
    agentStances.value = {};
    stanceSummary.value = emptySummary();
    agentCount.value = 0;
    scoringMethod.value = "";
    scoringAvailable.value = false;
    analyzedDecision.value = "";

    // Send decision and Turnstile token

    const response =
      await axios.post(

        "/api/analyze",

        {
          decision: cleanedDecision,
          turnstile_token: turnstileToken.value
        }

      );

    const data = response.data;

    if (data?.success !== true) {

      analysisError.value =
        data?.error || "Analysis failed.";

      return;

    }

    // Validate response shape before showing private analysis results.
    if (!data.agents || typeof data.agents !== "object" ||
        Array.isArray(data.agents) || typeof data.moderator !== "string") {
      throw new Error("Invalid analysis response");
    }

    agents.value = Object.entries(data.agents);
    moderator.value = data.moderator;
    analyzedDecision.value = cleanedDecision;
    applyScoringMetadata(data);

  }

  catch (error) {

    analysisError.value =
      error.response?.data?.error ||
      "Unable to complete the analysis. Please try again later.";

    console.error(
      "Analysis failed:",
      error.response?.status || "Connection error"
    );

  }

  finally {

    // Turnstile tokens are intended for single use

    turnstileToken.value = "";

    loading.value = false;

    // Generate fresh verification for the next request

    turnstileWidget.value?.reset();

  }

};

// Render AI-generated Markdown

const renderMarkdown = (text) => {

  return md.render(
    typeof text === "string" ? text : ""
  );

};

// Executive agent configuration

const getAgentDetails = (name) => {

  const details = {

    "CEO Agent": {

      icon: "👔",

      color: "bg-indigo-600"

    },

    "CFO Agent": {

      icon: "💰",

      color: "bg-emerald-600"

    },

    "CTO Agent": {

      icon: "⚙️",

      color: "bg-cyan-600"

    },

    "Marketing Agent": {

      icon: "📈",

      color: "bg-orange-600"

    },

    "Legal Agent": {

      icon: "⚖️",

      color: "bg-purple-600"

    },

    "Risk Agent": {

      icon: "🚨",

      color: "bg-red-600"

    },

    "Ethics Agent": {

      icon: "🤝",

      color: "bg-teal-600"

    },

    "Sustainability Agent": {

      icon: "🌱",

      color: "bg-green-600"

    }

  };

  return details[name] || {

    icon: "🤖",

    color: "bg-slate-600"

  };

};

</script>

<template>

<div

  id="main-content"

  class="min-h-screen bg-slate-100 dark:bg-slate-950 dark:text-white"

>

  <Navbar />

  <!-- Homepage Hero Section -->

  <section
    class="max-w-7xl mx-auto px-4 py-10"
  >

    <div
      class="text-center"
    >

      <h1
        class="text-5xl font-bold"
      >

        WARROOM AI

      </h1>

      <p
        class="mt-4 text-slate-500 max-w-4xl mx-auto"
      >

        An AI Decision Intelligence Platform that helps businesses,
        NGOs, governments and communities explore transparent,
        informed decisions.

      </p>

      <div
        class="flex flex-wrap justify-center gap-3 mt-6"
      >

        <span
          class="bg-blue-100 text-blue-700 px-4 py-2 rounded-full font-semibold"
        >

          🧠 Multi-Agent Reasoning

        </span>

        <span
          class="bg-purple-100 text-purple-700 px-4 py-2 rounded-full font-semibold"
        >

          💡 RAG-Powered Intelligence

        </span>

        <span
          class="bg-green-100 text-green-700 px-4 py-2 rounded-full font-semibold"
        >

          ♿ Accessibility First

        </span>

        <span
          class="bg-orange-100 text-orange-700 px-4 py-2 rounded-full font-semibold"
        >

          ☁️ Multi-Provider AI

        </span>

        <span
          class="bg-pink-100 text-pink-700 px-4 py-2 rounded-full font-semibold"
        >

          🌍 Social Impact Ready

        </span>

      </div>

    </div>

  </section>

  <!-- Decision Intelligence Workspace -->

  <section
    class="max-w-5xl mx-auto px-4 pb-10"
  >

    <div
      class="bg-white dark:bg-slate-900 rounded-3xl shadow-xl p-5 sm:p-8"
    >

      <h2
        class="text-3xl font-bold mb-6"
      >

        AI Decision Intelligence Workspace

      </h2>

      <div
        class="relative"
      >

        <textarea

          aria-describedby="decision-privacy-notice"

          aria-label="Decision Input"

          spellcheck="true"

          v-model="decision"

          :maxlength="MAX_DECISION_LENGTH"

          :disabled="loading"

          rows="6"

          placeholder="Example: Should we launch EV charging stations in rural Japan?"

          class="w-full rounded-2xl border border-slate-300 dark:border-slate-700 dark:bg-slate-800 p-5 pr-20 resize-none focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-70"

        ></textarea>

        <!-- Voice Input Button -->

        <button

          type="button"

          @click="startVoiceInput"

          :disabled="loading"

          aria-label="Start Voice Input"

          title="Voice Input"

          class="absolute bottom-4 right-4 flex items-center justify-center w-12 h-12 rounded-full bg-gradient-to-r from-blue-600 to-purple-600 hover:scale-110 transition duration-300 shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"

        >

          <svg

            xmlns="http://www.w3.org/2000/svg"

            fill="none"

            viewBox="0 0 24 24"

            stroke-width="1.8"

            stroke="currentColor"

            class="w-6 h-6 text-white"

          >

            <path

              stroke-linecap="round"

              stroke-linejoin="round"

              d="M12 18.75a6.75 6.75 0 006.75-6.75V8.25a.75.75 0 00-1.5 0V12a5.25 5.25 0 11-10.5 0V8.25a.75.75 0 00-1.5 0V12A6.75 6.75 0 0012 18.75zm0 0v3m-3-3h6"

            />

          </svg>

        </button>

      </div>

      <!-- Decision Character Counter -->

      <div

        class="mt-2 text-right text-sm"

        :class="
          decision.length > MAX_DECISION_LENGTH
            ? 'text-red-600'
            : 'text-slate-500'
        "

      >

        {{ decision.length }} / {{ MAX_DECISION_LENGTH }} characters

      </div>

      <!-- Explain data handling before submission -->
      <div
        id="decision-privacy-notice"
        class="mt-4 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 p-4 text-sm text-slate-600 dark:text-slate-300"
      >
        <p class="font-semibold mb-1">🔒 Before you submit</p>
        <p>
          Your decision is sent to external AI providers (Groq, Google Gemini
          or Cloudflare Workers AI) and successful analyses are stored in
          MongoDB Atlas. History is associated with your browser session;
          it is not end-to-end encrypted. Avoid confidential business details,
          passwords and sensitive personal information. Voice input may also
          use your browser's speech recognition service.
        </p>
      </div>

      <!-- Cloudflare Turnstile Security Verification -->

      <TurnstileWidget

        ref="turnstileWidget"

        @verified="turnstileToken = $event"

      />

      <!-- Analysis Error Message -->

      <div

        v-if="analysisError"

        role="alert"

        class="mt-4 rounded-xl bg-red-100 dark:bg-red-950 text-red-700 dark:text-red-300 p-4 text-sm"

      >

        {{ analysisError }}

      </div>

      <!-- Start Executive Debate Button -->

      <button

        type="button"

        @click="analyzeDecision"

        :disabled="
          loading ||
          !turnstileToken ||
          !decision.trim() ||
          decision.trim().length > MAX_DECISION_LENGTH
        "

        :aria-busy="loading"

        aria-label="Analyze Decision"

        class="w-full mt-6 py-4 rounded-2xl bg-blue-600 hover:bg-blue-700 text-white font-semibold text-lg transition disabled:opacity-50 disabled:cursor-not-allowed"

      >

        {{
          loading
            ? "⚡ Executive Agents Debating..."
            : "Start Executive Debate"
        }}

      </button>

      <!-- Security Verification Instructions -->

      <div

        v-if="!turnstileToken && !loading"

        class="mt-3 text-center text-sm text-slate-500"

      >

        Complete security verification before starting your analysis.

      </div>

      <!-- Public Demo Usage Notice -->

      <div
        class="mt-4 text-center text-xs text-slate-500"
      >

        This public demo has a shared daily analysis limit
        to maintain fair access and responsible AI usage.

      </div>

      <!-- Loading State -->

      <div

        v-if="loading"

        role="status"

        aria-live="polite"

        class="mt-6 text-center"

      >

        <div
          class="text-lg font-semibold"
        >

          🤖 Executive Reasoning Agents are discussing...

        </div>

        <div
          class="mt-3 flex flex-wrap justify-center gap-3 text-slate-500"
        >

          <span>👔 CEO</span>

          <span>💰 CFO</span>

          <span>⚙️ CTO</span>

          <span>📈 Marketing</span>

          <span>⚖️ Legal</span>

          <span>🚨 Risk</span>

          <span>🤝 Ethics</span>

          <span>🌱 Sustainability</span>

        </div>

        <div
          class="mt-4 text-sm text-slate-500"
        >

          Generating expert opinions and the final board recommendation.

        </div>

        <div
          class="mt-5 flex justify-center"
        >

          <div
            class="w-8 h-8 rounded-full border-4 border-blue-200 border-t-blue-600 animate-spin"
          ></div>

        </div>

      </div>

    </div>

  </section>

  <!-- Executive Board Voting Summary -->
  <section
    v-if="agents.length"
    class="max-w-7xl mx-auto px-4 pb-10"
    aria-labelledby="voting-heading"
  >
    <div class="bg-white dark:bg-slate-900 rounded-3xl shadow-xl p-5 sm:p-8">
      <h2 id="voting-heading" class="text-3xl sm:text-4xl font-bold text-center">
        Executive Board Voting Summary
      </h2>
      <p class="mt-3 text-center text-slate-600 dark:text-slate-400">
        {{ knownStanceCount }} of {{ agentCount }} agent stances available
      </p>
      <p class="mt-4 text-sm text-slate-600 dark:text-slate-300 break-words whitespace-pre-wrap">
        <strong>Analyzed decision:</strong> {{ analyzedDecision }}
      </p>

      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mt-6">
        <div
          v-for="item in stanceCards"
          :key="item.key"
          :class="[item.badge, 'rounded-2xl p-5 text-center']"
        >
          <div aria-hidden="true" class="text-2xl font-bold">{{ item.icon }}</div>
          <h3 class="font-semibold mt-2">{{ item.label }}</h3>
          <p class="text-4xl font-bold mt-3">{{ item.count }}/{{ agentCount }}</p>
          <p class="text-sm mt-2">{{ item.percentage.toFixed(1) }}% of agents</p>
        </div>
      </div>

      <div class="flex h-4 rounded-full overflow-hidden bg-slate-200 dark:bg-slate-700 mt-6" aria-hidden="true">
        <div
          v-for="item in stanceCards"
          :key="item.key"
          :class="item.color"
          :style="{ width: item.percentage + '%' }"
        ></div>
      </div>

      <div class="grid md:grid-cols-2 gap-6 mt-8">
        <div class="bg-green-100 dark:bg-green-200 rounded-3xl p-6 text-center text-slate-900">
          <div class="text-4xl" aria-hidden="true">🤝</div>
          <h3 class="font-bold text-2xl mt-3">Stance Agreement</h3>
          <p class="text-5xl font-bold text-green-700 mt-4">
            {{ scoringAvailable ? consensusScore + '%' : 'N/A' }}
          </p>
          <p class="mt-3 text-sm">Pairs of agents with matching positions</p>
        </div>
        <div class="bg-pink-100 dark:bg-pink-200 rounded-3xl p-6 text-center text-slate-900">
          <div class="text-4xl" aria-hidden="true">⚔️</div>
          <h3 class="font-bold text-2xl mt-3">Stance Disagreement</h3>
          <p class="text-5xl font-bold text-pink-700 mt-4">
            {{ scoringAvailable ? conflictScore + '%' : 'N/A' }}
          </p>
          <p class="mt-3 text-sm">Pairs of agents with different positions</p>
        </div>
      </div>

      <p v-if="!scoringAvailable" role="status" class="mt-5 rounded-xl bg-amber-100 dark:bg-amber-950 text-amber-900 dark:text-amber-200 p-4 text-sm">
        Agreement scores are unavailable because complete, valid scoring
        information was not returned. You can still read the executive reports
        and moderator recommendation below.
      </p>

      <h3 class="text-xl font-bold mt-8 mb-4">Individual Executive Positions</h3>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
        <div
          v-for="[name] in agents"
          :key="name"
          class="flex flex-wrap items-center justify-between gap-2 rounded-xl bg-slate-100 dark:bg-slate-800 p-3"
        >
          <span class="font-medium">{{ getAgentDetails(name).icon }} {{ name }}</span>
          <span :class="[getStanceDetails(name).badge, 'rounded-full px-3 py-1 text-xs font-semibold']">
            {{ getStanceDetails(name).label }}
          </span>
        </div>
      </div>

      <div class="mt-6 rounded-xl border border-slate-200 dark:border-slate-700 p-4 text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
        <p class="font-semibold mb-2">Understanding the scores</p>
        <p>
          Pairwise Stance Agreement v2 compares the declared positions of
          every pair of agents. Eight agents form 28 unique pairs.
          Agreement is the percentage with identical stance labels;
          disagreement is its complement. These are not confidence scores
          or probabilities of business success. Unanimous rejection or
          uncertainty can also yield 100% agreement. Matching labels do not
          necessarily mean matching reasons or conditions.
        </p>
        <p class="mt-2">Scoring method: {{ scoringMethod === SCORING_METHOD ? 'Pairwise Stance Agreement v2' : 'Unavailable or unsupported' }}</p>
      </div>
    </div>
  </section>

  <!-- Executive Reasoning Agents -->

  <section

    v-if="agents.length"

    class="max-w-7xl mx-auto px-4 pb-10"

  >

    <h2
      class="text-4xl font-bold text-center mb-10"
    >

      Executive Reasoning Agents

    </h2>

    <div
      class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-8"
    >

      <div

        v-for="[name, result] in agents"

        :key="name"

        class="bg-white dark:bg-slate-900 rounded-3xl shadow-xl overflow-hidden"

      >

        <div

          :class="[

            getAgentDetails(name).color,

            'text-white p-5 text-xl font-bold'

          ]"

        >

          {{ getAgentDetails(name).icon }}

          {{ name }}

        </div>

        <div
          class="p-6"
        >
          <div class="mb-4">
            <span :class="[getStanceDetails(name).badge, 'inline-block rounded-full px-3 py-1 text-xs font-semibold']">
              Stance: {{ getStanceDetails(name).label }}
            </span>
          </div>

          <div

            class="ai-report prose dark:prose-invert max-w-none"

            v-html="renderMarkdown(result)"

          ></div>

        </div>

      </div>

    </div>

  </section>

  <!-- Board Moderator Recommendation -->

  <section

    v-if="moderator"

    class="max-w-7xl mx-auto px-4 pb-20"

  >

    <div
      class="bg-white dark:bg-slate-900 rounded-3xl shadow-xl overflow-hidden"
    >

      <div
        class="bg-purple-600 text-white p-5 text-2xl font-bold"
      >

        🏛️ Board Moderator Recommendation

      </div>

      <div
        class="p-8"
      >

        <div

          class="ai-report prose dark:prose-invert max-w-none"

          v-html="renderMarkdown(moderator)"

        ></div>

      </div>

    </div>

    <!-- AI Disclaimer -->

    <div
      class="mt-6 rounded-2xl border border-slate-200 dark:border-slate-800 p-4 text-center text-sm text-slate-500"
    >

      AI-generated recommendations are intended to support
      decision-making and should be independently verified.
      They are not a substitute for professional advice.

    </div>

  </section>

  <Footer />

</div>

</template>

<style scoped>
.ai-report {
  line-height: 1.7;
  overflow-wrap: anywhere;
}
.ai-report :deep(h1),
.ai-report :deep(h2),
.ai-report :deep(h3),
.ai-report :deep(h4) {
  font-size: 1.125rem;
  line-height: 1.45;
  font-weight: 700;
  margin: 1.25rem 0 0.65rem;
  color: inherit;
}
.ai-report :deep(h1:first-child),
.ai-report :deep(h2:first-child) {
  margin-top: 0;
}
.ai-report :deep(p) {
  margin: 0.65rem 0;
}
.ai-report :deep(ul),
.ai-report :deep(ol) {
  padding-inline-start: 1.4rem;
  margin: 0.65rem 0 1rem;
}
.ai-report :deep(ul) { list-style-type: disc; }
.ai-report :deep(ol) { list-style-type: decimal; }
.ai-report :deep(li) { margin: 0.3rem 0; }
.ai-report :deep(pre) { overflow-x: auto; }
.ai-report :deep(a) { text-decoration: underline; }
</style>
