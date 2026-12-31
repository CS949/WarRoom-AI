<script setup>

import { ref, computed, onMounted } from "vue";
import axios from "axios";

import Navbar from "../components/Navbar.vue";
import Footer from "../components/Footer.vue";


// Scoring configuration

const SCORING_METHOD = "pairwise_stance_v2";

const MAX_HISTORY_RECORDS = 50;

const EXPECTED_AGENT_COUNT = 8;


// Reactive state

const history = ref([]);

const loading = ref(false);

const historyError = ref("");


// Executive stance categories

const stanceCategories = [

  {
    key: "PROCEED",
    label: "Proceed",
    color: "bg-green-600",
    text: "text-green-700 dark:text-green-300"
  },

  {
    key: "CONDITIONAL",
    label: "Conditional",
    color: "bg-amber-500",
    text: "text-amber-700 dark:text-amber-300"
  },

  {
    key: "DO NOT PROCEED",
    label: "Do Not Proceed",
    color: "bg-red-600",
    text: "text-red-700 dark:text-red-300"
  },

  {
    key: "INSUFFICIENT INFORMATION",
    label: "Insufficient Information",
    color: "bg-slate-500",
    text: "text-slate-700 dark:text-slate-300"
  },

  {
    key: "UNKNOWN",
    label: "Unknown / Missing",
    color: "bg-slate-300 dark:bg-slate-600",
    text: "text-slate-600 dark:text-slate-400"
  }

];


// Validate percentage values

const isPercentage = (value) => {

  return (

    Number.isInteger(value) &&
    value >= 0 &&
    value <= 100

  );

};


// Identify current scoring methodology

const isCurrentMethod = (item) => {

  return item.scoring_method === SCORING_METHOD;

};


// Validate agreement and disagreement scores

const hasValidScorePair = (item) => {

  return (

    isPercentage(item.consensus_score) &&

    isPercentage(item.conflict_score) &&

    item.consensus_score + item.conflict_score === 100

  );

};


// Validate executive voting summary

const validStanceSummary = (item) => {

  const summary = item.stance_summary;

  if (

    !isCurrentMethod(item) ||

    item.agent_count !== EXPECTED_AGENT_COUNT ||

    !summary ||

    typeof summary !== "object" ||

    Array.isArray(summary)

  ) {

    return false;

  }

  const counts = stanceCategories.map(
    ({ key }) => summary[key]
  );

  return (

    counts.every(

      (value) =>

        Number.isInteger(value) &&

        value >= 0 &&

        value <= EXPECTED_AGENT_COUNT

    ) &&

    counts.reduce(
      (sum, value) => sum + value,
      0
    ) === EXPECTED_AGENT_COUNT

  );

};


// Validate current scoring results

const hasCurrentScores = (item) => {

  return (

    isCurrentMethod(item) &&

    item.scoring_available === true &&

    item.agent_count === EXPECTED_AGENT_COUNT &&

    hasValidScorePair(item) &&

    validStanceSummary(item) &&

    item.stance_summary.UNKNOWN === 0

  );

};


// Format unavailable scores

const formatScore = (value) => {

  return isPercentage(value)
    ? `${value}%`
    : "N/A";

};


// Calculate stance distribution percentage

const stancePercentage = (item, key) => {

  return (

    item.stance_summary[key] /
    item.agent_count

  ) * 100;

};


// Load private decision history

const loadHistory = async () => {

  if (loading.value) {

    return;

  }

  loading.value = true;

  historyError.value = "";

  try {

    const { data } = await axios.get(
      "/api/history"
    );

    // Validate API response

    if (

      !Array.isArray(data) ||

      data.some(

        (item) =>

          !item ||

          typeof item !== "object" ||

          Array.isArray(item)

      )

    ) {

      throw new Error(
        "Invalid history response"
      );

    }

    history.value = data;

  }

  catch (error) {

    history.value = [];

    const message =
      error.response?.data?.error;

    historyError.value =

      typeof message === "string" && message

        ? message

        : "Unable to retrieve decision history. Please try again later.";

    console.error(

      "History retrieval failed:",

      error.response?.status ||
      "Connection or response error"

    );

  }

  finally {

    loading.value = false;

  }

};


onMounted(loadHistory);


// Executive analytics

const totalDecisions = computed(() => {

  return history.value.length;

});


const scoredDecisions = computed(() => {

  return history.value.filter(
    hasCurrentScores
  );

});


const legacyCount = computed(() => {

  return history.value.filter(

    (item) => !isCurrentMethod(item)

  ).length;

});


const unavailableCount = computed(() => {

  return history.value.filter(

    (item) =>

      isCurrentMethod(item) &&

      !hasCurrentScores(item)

  ).length;

});


// Calculate averages using valid v2 records only

const averageScore = (key) => {

  const records = scoredDecisions.value;

  if (!records.length) {

    return null;

  }

  return Math.round(

    records.reduce(

      (sum, item) => sum + item[key],

      0

    ) / records.length

  );

};


const averageAgreement = computed(() => {

  return averageScore(
    "consensus_score"
  );

});


// Keep displayed complementary scores totaling 100%

const averageDisagreement = computed(() => {

  return averageAgreement.value === null

    ? null

    : 100 - averageAgreement.value;

});


const latestDecision = computed(() => {

  return (

    history.value[0]?.decision ||

    "No decisions yet"

  );

});

</script>


<template>

  <div

    id="main-content"

    class="min-h-screen bg-slate-100 dark:bg-slate-950 dark:text-white"

  >

    <Navbar />


    <main

      class="max-w-7xl mx-auto px-4 py-10 sm:py-16"

    >

      <!-- Page Header -->

      <div class="text-center mb-10">

        <h1

          class="text-4xl sm:text-5xl font-bold"

        >

          Executive Analytics

        </h1>

        <p

          class="mt-4 text-slate-600 dark:text-slate-400 max-w-3xl mx-auto"

        >

          Explore your strategic decision history and
          executive stance-agreement analytics.

        </p>

        <span

          class="inline-block mt-4 px-4 py-2 rounded-full bg-blue-100 text-blue-700 dark:bg-blue-950 dark:text-blue-300 text-sm font-semibold"

        >

          🔒 Private Browser-Session History

        </span>

        <p

          class="mt-3 text-sm text-slate-600 dark:text-slate-400"

        >

          History is associated with this browser session.
          Up to the latest {{ MAX_HISTORY_RECORDS }}
          decisions are shown.

        </p>

      </div>


      <!-- Executive Analytics Summary -->

      <template v-if="!loading && !historyError">

        <section

          aria-label="Executive analytics summary"

          class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5 mb-6"

        >

          <!-- Recent Decisions -->

          <div

            class="bg-blue-100 dark:bg-blue-950 rounded-3xl p-6 shadow-sm"

          >

            <h2

              class="font-semibold text-blue-800 dark:text-blue-200"

            >

              Recent Decisions

            </h2>

            <p

              class="text-4xl font-bold mt-4 text-blue-700 dark:text-blue-300"

            >

              {{ totalDecisions }}

            </p>

            <p

              class="text-sm mt-3 text-blue-800 dark:text-blue-200"

            >

              Latest {{ MAX_HISTORY_RECORDS }}
              records at most

            </p>

          </div>


          <!-- Average Stance Agreement -->

          <div

            class="bg-green-100 dark:bg-green-950 rounded-3xl p-6 shadow-sm"

          >

            <h2

              class="font-semibold text-green-800 dark:text-green-200"

            >

              Average Stance Agreement

            </h2>

            <p

              class="text-4xl font-bold mt-4 text-green-700 dark:text-green-300"

            >

              {{ formatScore(averageAgreement) }}

            </p>

            <p

              class="text-sm mt-3 text-green-800 dark:text-green-200"

            >

              {{ scoredDecisions.length }}
              valid v2 analyses

            </p>

          </div>


          <!-- Average Stance Disagreement -->

          <div

            class="bg-pink-100 dark:bg-pink-950 rounded-3xl p-6 shadow-sm"

          >

            <h2

              class="font-semibold text-pink-800 dark:text-pink-200"

            >

              Average Stance Disagreement

            </h2>

            <p

              class="text-4xl font-bold mt-4 text-pink-700 dark:text-pink-300"

            >

              {{ formatScore(averageDisagreement) }}

            </p>

            <p

              class="text-sm mt-3 text-pink-800 dark:text-pink-200"

            >

              {{ scoredDecisions.length }}
              valid v2 analyses

            </p>

          </div>


          <!-- Latest Decision -->

          <div

            class="bg-purple-100 dark:bg-purple-950 rounded-3xl p-6 shadow-sm min-w-0"

          >

            <h2

              class="font-semibold text-purple-800 dark:text-purple-200"

            >

              Latest Decision

            </h2>

            <p

              class="mt-4 font-semibold text-purple-800 dark:text-purple-200 break-words line-clamp-4"

            >

              {{ latestDecision }}

            </p>

          </div>

        </section>


        <!-- Scoring Methodology -->

        <div

          class="bg-white dark:bg-slate-900 rounded-2xl p-5 mb-10 border border-slate-200 dark:border-slate-800"

        >

          <h2 class="font-semibold mb-3">

            Scoring Methodology

          </h2>

          <p

            class="text-sm leading-6 text-slate-600 dark:text-slate-300"

          >

            Averages include only valid Pairwise Stance
            Agreement v2 results.

            Agreement measures matching AI agent stance
            labels across 28 pairs of eight agents.

            Disagreement measures differing labels,
            not the severity of conflict.

            Neither score measures the probability
            of success.

          </p>

          <div

            class="flex flex-wrap gap-x-6 gap-y-2 mt-4 text-sm text-slate-600 dark:text-slate-300"

          >

            <span>

              Valid v2 analyses:

              <strong>
                {{ scoredDecisions.length }}
              </strong>

            </span>

            <span>

              Legacy / other methods excluded:

              <strong>
                {{ legacyCount }}
              </strong>

            </span>

            <span>

              Unavailable v2 scores excluded:

              <strong>
                {{ unavailableCount }}
              </strong>

            </span>

          </div>

        </div>

      </template>


      <!-- Decision History -->

      <section

        aria-labelledby="history-heading"

        :aria-busy="loading"

      >

        <!-- History Header -->

        <div

          class="flex flex-wrap items-center justify-between gap-4 mb-6"

        >

          <h2

            id="history-heading"

            class="text-2xl sm:text-3xl font-bold"

          >

            Decision History

          </h2>

          <button

            type="button"

            @click="loadHistory"

            :disabled="loading"

            class="px-5 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-semibold transition disabled:opacity-50 disabled:cursor-not-allowed"

          >

            {{

              loading

                ? "Refreshing…"

                : "↻ Refresh History"

            }}

          </button>

        </div>


        <!-- Loading State -->

        <div

          v-if="loading"

          role="status"

          class="bg-white dark:bg-slate-900 rounded-3xl p-10 text-center"

        >

          <div

            aria-hidden="true"

            class="mx-auto w-8 h-8 rounded-full border-4 border-blue-200 border-t-blue-600 animate-spin"

          ></div>

          <p

            class="mt-4 text-slate-600 dark:text-slate-300"

          >

            Loading your decision history…

          </p>

        </div>


        <!-- Error State -->

        <div

          v-else-if="historyError"

          role="alert"

          class="rounded-2xl bg-red-100 dark:bg-red-950 text-red-800 dark:text-red-200 p-6"

        >

          <p>

            {{ historyError }}

          </p>

          <button

            type="button"

            @click="loadHistory"

            class="mt-4 px-4 py-2 rounded-lg bg-red-700 text-white font-semibold"

          >

            Try Again

          </button>

        </div>


        <!-- Empty History State -->

        <div

          v-else-if="!history.length"

          class="bg-white dark:bg-slate-900 rounded-3xl p-10 text-center shadow-sm"

        >

          <p

            class="text-4xl"

            aria-hidden="true"

          >

            📋

          </p>

          <h3

            class="text-xl font-semibold mt-4"

          >

            No decisions yet

          </h3>

          <p

            class="mt-3 text-slate-600 dark:text-slate-400"

          >

            Completed analyses from this browser
            session will appear here.

          </p>

          <a

            href="/"

            class="inline-block mt-6 px-6 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-semibold"

          >

            Start a New Analysis

          </a>

        </div>


        <!-- Saved Decision Records -->

        <div

          v-else

          class="space-y-5"

        >

          <article

            v-for="(item, index) in history"

            :key="index"

            class="bg-white dark:bg-slate-900 rounded-3xl p-5 sm:p-7 shadow-sm border border-slate-200 dark:border-slate-800"

          >

            <!-- Decision Number and Scoring Version -->

            <div

              class="flex flex-wrap items-center gap-3 mb-3"

            >

              <span

                class="text-xs font-semibold text-slate-500 dark:text-slate-400"

              >

                Decision {{ index + 1 }}

              </span>

              <span

                v-if="isCurrentMethod(item)"

                class="rounded-full px-3 py-1 text-xs font-semibold bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-200"

              >

                Pairwise Stance Agreement v2

              </span>

              <span

                v-else

                class="rounded-full px-3 py-1 text-xs font-semibold bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-300"

              >

                {{

                  !item.scoring_method ||

                  item.scoring_method === "legacy_unversioned"

                    ? "Legacy / Unversioned"

                    : "Other scoring method"

                }}

              </span>

            </div>


            <!-- Decision Text -->

            <h3

              class="text-lg sm:text-xl font-semibold whitespace-pre-wrap break-words"

            >

              {{ item.decision || "No Decision" }}

            </h3>


            <!-- Current Scoring Method -->

            <div

              v-if="isCurrentMethod(item)"

              class="mt-5"

            >

              <div class="grid grid-cols-2 gap-3">

                <!-- Stance Agreement -->

                <div

                  class="rounded-xl p-4 bg-green-50 dark:bg-green-950 text-green-800 dark:text-green-200"

                >

                  <p class="text-sm">

                    Stance Agreement

                  </p>

                  <p

                    class="mt-2 text-2xl font-bold"

                  >

                    {{

                      hasCurrentScores(item)

                        ? formatScore(
                            item.consensus_score
                          )

                        : "N/A"

                    }}

                  </p>

                </div>


                <!-- Stance Disagreement -->

                <div

                  class="rounded-xl p-4 bg-pink-50 dark:bg-pink-950 text-pink-800 dark:text-pink-200"

                >

                  <p class="text-sm">

                    Stance Disagreement

                  </p>

                  <p

                    class="mt-2 text-2xl font-bold"

                  >

                    {{

                      hasCurrentScores(item)

                        ? formatScore(
                            item.conflict_score
                          )

                        : "N/A"

                    }}

                  </p>

                </div>

              </div>


              <!-- Agreement Distribution Bar -->

              <div

                v-if="hasCurrentScores(item)"

                aria-hidden="true"

                class="flex h-3 rounded-full overflow-hidden mt-4 bg-slate-200 dark:bg-slate-800"

              >

                <div

                  class="bg-green-600"

                  :style="{

                    width: `${item.consensus_score}%`

                  }"

                ></div>

                <div

                  class="bg-pink-600"

                  :style="{

                    width: `${item.conflict_score}%`

                  }"

                ></div>

              </div>


              <!-- Unavailable Scoring Notice -->

              <p

                v-else

                class="mt-4 text-sm text-slate-600 dark:text-slate-400"

              >

                Agreement scores are unavailable because
                valid, complete scoring information is missing.

                This record is excluded from averages.

              </p>


              <!-- Executive Board Voting Summary -->

              <div

                v-if="validStanceSummary(item)"

                class="mt-5 border-t border-slate-200 dark:border-slate-800 pt-5"

              >

                <h4 class="font-semibold">

                  Executive Board Voting Summary

                </h4>

                <p

                  class="mt-1 text-xs text-slate-600 dark:text-slate-400"

                >

                  {{

                    item.agent_count -

                    item.stance_summary.UNKNOWN

                  }}

                  of {{ item.agent_count }}

                  stances available

                </p>


                <!-- Voting Distribution Bar -->

                <div

                  aria-hidden="true"

                  class="flex h-3 rounded-full overflow-hidden mt-3 bg-slate-200 dark:bg-slate-800"

                >

                  <div

                    v-for="category in stanceCategories"

                    :key="category.key"

                    :class="category.color"

                    :style="{

                      width: `${stancePercentage(
                        item,
                        category.key
                      )}%`

                    }"

                  ></div>

                </div>


                <!-- Voting Distribution Legend -->

                <div

                  class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 mt-4"

                >

                  <div

                    v-for="category in stanceCategories"

                    :key="category.key"

                    class="flex items-center gap-2 text-sm"

                  >

                    <span

                      aria-hidden="true"

                      class="w-3 h-3 rounded-sm shrink-0"

                      :class="category.color"

                    ></span>

                    <span :class="category.text">

                      {{ category.label }}:

                      <strong>

                        {{

                          item.stance_summary[
                            category.key
                          ]

                        }}/{{ item.agent_count }}

                      </strong>

                    </span>

                  </div>

                </div>

              </div>


              <!-- Missing Voting Summary -->

              <p

                v-else

                class="mt-4 text-sm text-slate-600 dark:text-slate-400"

              >

                Voting summary unavailable for this record.

              </p>

            </div>


            <!-- Legacy Scoring Method -->

            <div

              v-else

              class="mt-5 p-4 bg-slate-100 dark:bg-slate-800 rounded-xl text-sm text-slate-700 dark:text-slate-300"

            >

              <p

                v-if="hasValidScorePair(item)"

                class="font-semibold"

              >

                Previous consensus:

                {{ formatScore(item.consensus_score) }}

                ·

                Previous conflict:

                {{ formatScore(item.conflict_score) }}

              </p>

              <p

                v-else

                class="font-semibold"

              >

                Previous scores: N/A

              </p>

              <p class="mt-2">

                These scores use an unversioned or
                different methodology.

                They are not comparable with v2 stance
                scores and are excluded from current averages.

              </p>

            </div>

          </article>

        </div>

      </section>


      <!-- Privacy and Responsible AI Notice -->

      <aside

        class="mt-8 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-5 text-sm leading-6 text-slate-600 dark:text-slate-300"

      >

        <h2

          class="font-semibold text-slate-900 dark:text-white mb-2"

        >

          🔒 Privacy &amp; Responsible AI

        </h2>

        <p>

          History is isolated using signed browser-session
          cookies, not account authentication.

          Other people using the same browser session may
          see your history.

          Clearing cookies can remove access to saved
          decisions without deleting their database records.

          Submitted decisions are processed by external
          AI providers and stored in MongoDB Atlas.

          Do not submit confidential or sensitive information.

          AI-generated recommendations should be
          independently verified.

        </p>

      </aside>

    </main>


    <Footer />

  </div>

</template>
