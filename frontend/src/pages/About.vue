<script setup>

import Navbar from "../components/Navbar.vue";
import Footer from "../components/Footer.vue";


// Executive AI agents

const agents = [
  {
    icon: "👔",
    name: "CEO Agent",
    description: "Business strategy, leadership, competitive advantage and organizational growth."
  },
  {
    icon: "💰",
    name: "CFO Agent",
    description: "Financial feasibility, budgeting, ROI, profitability and cash flow."
  },
  {
    icon: "⚙️",
    name: "CTO Agent",
    description: "Technology feasibility, infrastructure, scalability and innovation."
  },
  {
    icon: "📈",
    name: "Marketing Agent",
    description: "Customer demand, market opportunities, acquisition and brand positioning."
  },
  {
    icon: "⚖️",
    name: "Legal Agent",
    description: "Potential legal, regulatory, liability and compliance considerations."
  },
  {
    icon: "🚨",
    name: "Risk Agent",
    description: "Operational risks, economic uncertainty, failure modes and mitigation strategies."
  },
  {
    icon: "🤝",
    name: "Ethics Agent",
    description: "Responsible decision-making, fairness, transparency and human impact."
  },
  {
    icon: "🌱",
    name: "Sustainability Agent",
    description: "Environmental impact, resource efficiency and long-term sustainability."
  }
];


// Executive stance classifications

const stances = [
  {
    icon: "✅",
    name: "Proceed",
    value: "PROCEED",
    description: "Supports proceeding with the current proposal.",
    color: "bg-green-100 dark:bg-green-950 text-green-800 dark:text-green-300"
  },
  {
    icon: "⚠️",
    name: "Conditional",
    value: "CONDITIONAL",
    description: "Supports proceeding only after specific conditions, changes, validation or a limited pilot.",
    color: "bg-amber-100 dark:bg-amber-950 text-amber-800 dark:text-amber-300"
  },
  {
    icon: "❌",
    name: "Do Not Proceed",
    value: "DO NOT PROCEED",
    description: "Recommends rejecting the current proposal.",
    color: "bg-red-100 dark:bg-red-950 text-red-800 dark:text-red-300"
  },
  {
    icon: "❓",
    name: "Insufficient Information",
    value: "INSUFFICIENT INFORMATION",
    description: "Cannot recommend a position until essential information becomes available.",
    color: "bg-slate-200 dark:bg-slate-800 text-slate-700 dark:text-slate-300"
  }
];


// Illustrative scoring scenarios

const scoringExamples = [
  {
    scenario: "All 8 agents recommend proceeding",
    agreement: "100%",
    disagreement: "0%"
  },
  {
    scenario: "All 8 agents recommend rejection",
    agreement: "100%",
    disagreement: "0%"
  },
  {
    scenario: "All 8 agents recommend conditional approval",
    agreement: "100%",
    disagreement: "0%"
  },
  {
    scenario: "7 Proceed, 1 Conditional",
    agreement: "75%",
    disagreement: "25%"
  },
  {
    scenario: "5 Proceed, 3 Conditional",
    agreement: "46%",
    disagreement: "54%"
  },
  {
    scenario: "4 Proceed, 4 Do Not Proceed",
    agreement: "43%",
    disagreement: "57%"
  },
  {
    scenario: "2 agents in each of the four categories",
    agreement: "14%",
    disagreement: "86%"
  },
  {
    scenario: "One or more missing or invalid stances",
    agreement: "N/A",
    disagreement: "N/A"
  }
];


// AI provider architecture

const providers = [
  {
    name: "Groq",
    role: "Primary AI Provider",
    model: "GPT-OSS 20B and GPT-OSS 120B",
    description: "GPT-OSS 20B generates executive agent reports, while GPT-OSS 120B is the primary board moderator model.",
    color: "bg-orange-100 dark:bg-orange-950 text-orange-800 dark:text-orange-300"
  },
  {
    name: "Google Gemini",
    role: "Secondary AI Provider",
    model: "Gemini 3.5 Flash-Lite",
    description: "Provides automatic fallback when the primary provider encounters supported failures.",
    color: "bg-blue-100 dark:bg-blue-950 text-blue-800 dark:text-blue-300"
  },
  {
    name: "Cloudflare Workers AI",
    role: "Final AI Fallback",
    model: "GPT-OSS 20B",
    description: "Provides an additional fallback inference option when preceding providers fail.",
    color: "bg-amber-100 dark:bg-amber-950 text-amber-800 dark:text-amber-300"
  }
];


// Technology stack

const technologyStack = [
  {
    icon: "🎨",
    category: "Frontend",
    technologies: [
      "Vue.js 3",
      "Vite",
      "Tailwind CSS",
      "Axios",
      "Markdown-it"
    ]
  },
  {
    icon: "⚙️",
    category: "Backend",
    technologies: [
      "Python",
      "Flask",
      "REST API",
      "OpenAI-compatible SDK",
      "HTTPX"
    ]
  },
  {
    icon: "🧠",
    category: "Artificial Intelligence",
    technologies: [
      "Groq GPT-OSS 20B",
      "Groq GPT-OSS 120B",
      "Google Gemini 3.5 Flash-Lite",
      "Cloudflare Workers AI",
      "Automatic Provider Fallback"
    ]
  },
  {
    icon: "📚",
    category: "Knowledge Retrieval",
    technologies: [
      "SQLite FTS5",
      "BM25 Ranking",
      "Local Knowledge Base",
      "Retrieval-Augmented Generation"
    ]
  },
  {
    icon: "📊",
    category: "Decision Analytics",
    technologies: [
      "Structured Stance Extraction",
      "Pairwise Stance Agreement",
      "Deterministic Python Scoring",
      "Executive Voting Summary",
      "Versioned Scoring Metadata"
    ]
  },
  {
    icon: "🗄️",
    category: "Database",
    technologies: [
      "MongoDB Atlas M0",
      "PyMongo",
      "Atomic Database Operations",
      "Session-Based Record Ownership",
      "Versioned Decision History"
    ]
  },
  {
    icon: "🔐",
    category: "Security & Privacy",
    technologies: [
      "Cloudflare Turnstile",
      "Signed Flask Sessions",
      "HttpOnly Session Cookies",
      "Server-Side Input Validation",
      "Atomic Daily Usage Limiting",
      "Environment-Based Secrets"
    ]
  },
  {
    icon: "🎙️",
    category: "Accessibility",
    technologies: [
      "Browser Speech Recognition API",
      "Responsive Web Design",
      "Light & Dark Mode",
      "Accessible Form Controls"
    ]
  },
  {
    icon: "🧪",
    category: "Testing",
    technologies: [
      "Python unittest",
      "unittest.mock",
      "Flask Test Client",
      "API Integration Testing",
      "Security and Privacy Testing",
      "Regression Testing"
    ]
  },
  // {
  //   icon: "🚀",
  //   category: "Planned Deployment",
  //   technologies: [
  //     "Docker",
  //     "Gunicorn",
  //     "Voroa Nano Free",
  //     "GitHub",
  //     "Containerized Deployment"
  //   ]
  // }

  {
    icon: "🚀",
    category: "Planned Deployment",
    technologies: [
      "Vercel Free Hobby Tier",
      "GitHub",
      "Vue.js / Vite Frontend",
      "Python / Flask API",
      "Serverless Deployment"
    ]
  }
];


// Platform features

const features = [
  {
    icon: "🏛️",
    title: "Multi-Agent Intelligence",
    description: "Eight specialized AI executive agents evaluate decisions from different professional perspectives."
  },
  {
    icon: "🧑‍⚖️",
    title: "AI Board Moderator",
    description: "Synthesizes executive reports into a balanced recommendation, highlighting supported agreements, disagreements, opportunities and risks."
  },
  {
    icon: "📖",
    title: "Knowledge-Augmented Reasoning",
    description: "Retrieves relevant context from a local knowledge base using SQLite FTS5 and BM25 ranking."
  },
  {
    icon: "🔄",
    title: "Resilient AI Architecture",
    description: "Automatically attempts alternative AI providers when supported provider failures occur."
  },
  {
    icon: "🗳️",
    title: "Executive Board Voting",
    description: "Every executive agent is instructed to provide a standardized stance reflecting its overall recommendation."
  },
  {
    icon: "📊",
    title: "Deterministic Decision Analytics",
    description: "Calculates pairwise stance agreement and disagreement locally using Python, without additional AI inference."
  },
  {
    icon: "📈",
    title: "Versioned Executive Analytics",
    description: "Separates current stance-based scores from older unversioned scores and excludes unavailable results from current averages."
  },
  {
    icon: "🔒",
    title: "Private Decision History",
    description: "Associates stored decisions with signed browser sessions without requiring account registration."
  },
  {
    icon: "🛡️",
    title: "Usage Protection",
    description: "Uses Cloudflare Turnstile, input validation and an atomic daily rate limiter to reduce abuse and control resource usage."
  },
  {
    icon: "🎙️",
    title: "Accessibility First",
    description: "Supports voice input on compatible browsers, responsive layouts and light or dark appearance."
  }
];


// Potential applications

const useCases = [
  {
    icon: "🚀",
    name: "Startups & Entrepreneurs",
    description: "Evaluate business ideas, market entry strategies and product launches."
  },
  {
    icon: "🏢",
    name: "Businesses & Organizations",
    description: "Explore operational improvements, expansion strategies and investment considerations."
  },
  {
    icon: "🎓",
    name: "Students & Educators",
    description: "Learn strategic decision-making through simulated executive discussions."
  },
  {
    icon: "🤝",
    name: "NGOs & Social Enterprises",
    description: "Explore community initiatives, social impact and sustainable development."
  },
  {
    icon: "🌱",
    name: "Sustainability Initiatives",
    description: "Evaluate environmental considerations and responsible innovation."
  },
  {
    icon: "👤",
    name: "Individuals & Professionals",
    description: "Compare alternatives and gain structured perspectives on strategic decisions."
  }
];


// Application workflow

const workflow = [
  {
    title: "Submit a Strategic Decision",
    description: "Enter a strategic question using text or supported voice input.",
    color: "bg-blue-100 dark:bg-blue-950 text-blue-800 dark:text-blue-200"
  },
  {
    title: "Security & Usage Verification",
    description: "Validate the request, verify Cloudflare Turnstile and reserve the shared daily analysis allowance.",
    color: "bg-slate-100 dark:bg-slate-900"
  },
  {
    title: "Knowledge Retrieval",
    description: "Retrieve relevant local knowledge using SQLite FTS5 and BM25 ranking.",
    color: "bg-green-100 dark:bg-green-950 text-green-800 dark:text-green-200"
  },
  {
    title: "Eight Executive AI Agents",
    description: "Generate independent role-based executive reports containing opinions, benefits, risks and recommendations.",
    color: "bg-purple-100 dark:bg-purple-950 text-purple-800 dark:text-purple-200"
  },
  {
    title: "Executive Board Validation",
    description: "Verify that all eight expected executive agents have returned non-empty reports.",
    color: "bg-slate-100 dark:bg-slate-900"
  },
  {
    title: "Stance Extraction & Agreement Scoring",
    description: "Extract executive positions, calculate the voting distribution and compare matching stance pairs locally.",
    color: "bg-teal-100 dark:bg-teal-950 text-teal-800 dark:text-teal-200"
  },
  {
    title: "AI Board Moderator",
    description: "Synthesize the executive reports into a balanced final board recommendation.",
    color: "bg-orange-100 dark:bg-orange-950 text-orange-800 dark:text-orange-200"
  },
  {
    title: "Executive Dashboard & Private History",
    description: "Display executive votes, agreement scores and recommendations, and save versioned results to session-associated MongoDB records.",
    color: "bg-pink-100 dark:bg-pink-950 text-pink-800 dark:text-pink-200"
  }
];

</script>


<template>

  <div
    id="main-content"
    class="min-h-screen bg-white dark:bg-slate-950 dark:text-white"
  >

    <Navbar />


    <!-- Hero Section -->

    <section class="max-w-7xl mx-auto px-4 pt-16 pb-12 text-center">

      <span
        class="inline-block bg-blue-100 dark:bg-blue-950 text-blue-700 dark:text-blue-300 px-5 py-2 rounded-full font-semibold text-sm mb-6"
      >
        WarRoom-AI v2.0
      </span>

      <h1 class="text-4xl sm:text-5xl lg:text-6xl font-bold">
        About WarRoom AI
      </h1>

      <p class="text-xl sm:text-2xl text-blue-600 dark:text-blue-400 font-semibold mt-5">
        Multi-Agent Decision Intelligence Platform
      </p>

      <p class="max-w-3xl mx-auto text-slate-600 dark:text-slate-400 leading-8 mt-6">
        Bringing multiple AI-powered executive perspectives together
        to help individuals, businesses and organizations explore
        more informed strategic decisions.
      </p>

      <div class="flex flex-wrap justify-center gap-3 mt-8">

        <span class="bg-purple-100 dark:bg-purple-950 text-purple-700 dark:text-purple-300 px-4 py-2 rounded-full text-sm">
          Multi-Agent AI
        </span>

        <span class="bg-green-100 dark:bg-green-950 text-green-700 dark:text-green-300 px-4 py-2 rounded-full text-sm">
          RAG-Powered
        </span>

        <span class="bg-blue-100 dark:bg-blue-950 text-blue-700 dark:text-blue-300 px-4 py-2 rounded-full text-sm">
          Multi-Provider AI
        </span>

        <span class="bg-teal-100 dark:bg-teal-950 text-teal-700 dark:text-teal-300 px-4 py-2 rounded-full text-sm">
          Stance-Based Analytics
        </span>

        <span class="bg-pink-100 dark:bg-pink-950 text-pink-700 dark:text-pink-300 px-4 py-2 rounded-full text-sm">
          Privacy-Focused
        </span>

        <span class="bg-amber-100 dark:bg-amber-950 text-amber-700 dark:text-amber-300 px-4 py-2 rounded-full text-sm">
          Cost-Efficient Architecture
        </span>

      </div>

    </section>


    <!-- Project Overview and Vision -->

    <section class="max-w-7xl mx-auto px-4 py-10">

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">

        <div class="bg-slate-100 dark:bg-slate-900 rounded-3xl p-8 border border-slate-200 dark:border-slate-800">

          <div class="text-4xl">💡</div>

          <h2 class="text-2xl font-bold mt-5 mb-4">
            Project Overview
          </h2>

          <p class="leading-8 text-slate-600 dark:text-slate-300">

            WarRoom AI simulates an executive boardroom using
            eight specialized AI agents.

            Instead of relying on a single AI-generated opinion,
            the platform evaluates decisions from strategic,
            financial, technological, marketing, legal, risk,
            ethical and environmental perspectives.

            Each executive agent provides a structured report
            and an overall stance. A local scoring engine
            calculates agreement between these stances, while
            an AI moderator synthesizes the executive reports
            into a final board recommendation.

          </p>

        </div>

        <div class="bg-slate-100 dark:bg-slate-900 rounded-3xl p-8 border border-slate-200 dark:border-slate-800">

          <div class="text-4xl">🎯</div>

          <h2 class="text-2xl font-bold mt-5 mb-4">
            Our Vision
          </h2>

          <p class="leading-8 text-slate-600 dark:text-slate-300">

            To make strategic decision-making more transparent,
            understandable and accessible through collaborative
            artificial intelligence.

            WarRoom AI aims to support businesses, startups,
            educators, NGOs, healthcare organizations and
            individuals by making diverse perspectives easier
            to explore.

            Our broader vision includes responsible AI innovation,
            multilingual accessibility and meaningful social impact.

          </p>

        </div>

      </div>

    </section>


    <!-- Application Workflow -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <h2 class="text-3xl sm:text-4xl font-bold text-center mb-4">
        How WarRoom AI Works
      </h2>

      <p class="text-center text-slate-500 dark:text-slate-400 mb-10">
        From a single strategic question to a collaborative
        AI boardroom recommendation.
      </p>

      <div class="max-w-3xl mx-auto space-y-3 text-center">

        <template
          v-for="(step, index) in workflow"
          :key="step.title"
        >

          <div
            :class="step.color"
            class="rounded-2xl p-5 border border-slate-200 dark:border-slate-800"
          >

            <h3 class="text-xl font-bold">
              {{ index + 1 }}. {{ step.title }}
            </h3>

            <p class="text-sm mt-2 leading-6">
              {{ step.description }}
            </p>

          </div>

          <div
            v-if="index < workflow.length - 1"
            class="text-3xl text-slate-400"
            aria-hidden="true"
          >
            ↓
          </div>

        </template>

      </div>

    </section>


    <!-- Executive AI Agents -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <h2 class="text-3xl sm:text-4xl font-bold text-center mb-4">
        Meet Your AI Executive Board
      </h2>

      <p class="text-center text-slate-500 dark:text-slate-400 mb-10">
        Eight specialized AI agents with one collaborative objective.
      </p>

      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">

        <div
          v-for="agent in agents"
          :key="agent.name"
          class="bg-slate-100 dark:bg-slate-900 rounded-2xl border border-slate-200 dark:border-slate-800 p-6"
        >

          <div class="text-4xl mb-4">
            {{ agent.icon }}
          </div>

          <h3 class="text-xl font-bold mb-3">
            {{ agent.name }}
          </h3>

          <p class="text-sm leading-7 text-slate-600 dark:text-slate-300">
            {{ agent.description }}
          </p>

        </div>

      </div>

      <div class="mt-6 bg-gradient-to-r from-blue-700 to-indigo-800 text-white rounded-3xl p-8 text-center">

        <div class="text-5xl">🧑‍⚖️</div>

        <h3 class="text-2xl font-bold mt-4">
          AI Board Moderator
        </h3>

        <p class="font-semibold text-blue-200 mt-3">
          Primary Model: Groq GPT-OSS 120B
        </p>

        <p class="max-w-3xl mx-auto leading-8 mt-4">

          Reviews all eight executive reports, identifies supported
          areas of agreement and disagreement, summarizes major
          risks and opportunities, and generates a final
          board recommendation.

          The moderator synthesizes the reports but does not
          cast an additional executive vote.

        </p>

      </div>

    </section>


    <!-- AI Provider Architecture -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <h2 class="text-3xl sm:text-4xl font-bold text-center mb-4">
        Multi-Provider AI Architecture
      </h2>

      <p class="max-w-3xl mx-auto text-center text-slate-500 dark:text-slate-400 mb-10">
        A fallback-based architecture designed to reduce dependence
        on a single AI inference provider.
      </p>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">

        <div
          v-for="provider in providers"
          :key="provider.name"
          :class="provider.color"
          class="rounded-3xl p-7 border border-slate-200 dark:border-slate-800"
        >

          <p class="text-sm font-semibold uppercase tracking-wide">
            {{ provider.role }}
          </p>

          <h3 class="text-2xl font-bold mt-4">
            {{ provider.name }}
          </h3>

          <p class="font-semibold mt-3">
            {{ provider.model }}
          </p>

          <p class="text-sm leading-7 mt-4">
            {{ provider.description }}
          </p>

        </div>

      </div>

      <div class="mt-6 bg-slate-100 dark:bg-slate-900 rounded-2xl p-6 text-center">

        <h3 class="font-bold mb-3">
          Automatic Fallback Order
        </h3>

        <p class="font-semibold leading-8 text-blue-600 dark:text-blue-400">
          Groq → Google Gemini → Cloudflare Workers AI
        </p>

        <p class="text-sm text-slate-500 dark:text-slate-400 mt-3">

          Fallback is attempted when supported API failures occur.
          Successful responses depend on provider availability
          and quota limits.

        </p>

      </div>

    </section>


    <!-- Executive Voting Methodology -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <h2 class="text-3xl sm:text-4xl font-bold text-center mb-4">
        Executive Board Voting Methodology
      </h2>

      <p class="max-w-3xl mx-auto text-center text-slate-500 dark:text-slate-400 mb-10">

        Each executive agent is instructed to declare exactly
        one standardized stance based on its recommendation.

      </p>

      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">

        <div
          v-for="stance in stances"
          :key="stance.value"
          :class="stance.color"
          class="rounded-3xl p-6 border border-slate-200 dark:border-slate-800"
        >

          <div class="text-4xl mb-4">
            {{ stance.icon }}
          </div>

          <h3 class="text-xl font-bold mb-3">
            {{ stance.name }}
          </h3>

          <p class="text-sm leading-7">
            {{ stance.description }}
          </p>

        </div>

      </div>

      <div class="mt-6 bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl p-6">

        <h3 class="text-xl font-bold mb-3">
          Unknown or Missing Stance
        </h3>

        <p class="leading-7 text-slate-600 dark:text-slate-300">

          If an executive report does not contain a recognizable
          stance label, its position is marked as Unknown.

          Unknown is not a fifth decision category. It indicates
          that a valid stance could not be extracted from the
          AI-generated report.

          The report remains available, but agreement and
          disagreement scores are displayed as N/A.

        </p>

      </div>

    </section>


    <!-- Pairwise Stance Agreement -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <h2 class="text-3xl sm:text-4xl font-bold text-center mb-4">
        How Agreement Scores Are Calculated
      </h2>

      <p class="max-w-3xl mx-auto text-center text-slate-500 dark:text-slate-400 mb-10">

        WarRoom AI uses a deterministic pairwise stance-agreement
        algorithm rather than positive and negative keyword counting.

      </p>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">

        <div class="bg-blue-100 dark:bg-blue-950 rounded-3xl p-8 text-center">

          <div class="text-5xl font-bold text-blue-700 dark:text-blue-300">
            8
          </div>

          <h3 class="font-bold text-xl mt-4">
            Executive Agents
          </h3>

          <p class="text-sm leading-6 mt-3 text-blue-800 dark:text-blue-200">
            Every executive report contributes one valid stance.
          </p>

        </div>

        <div class="bg-purple-100 dark:bg-purple-950 rounded-3xl p-8 text-center">

          <div class="text-5xl font-bold text-purple-700 dark:text-purple-300">
            28
          </div>

          <h3 class="font-bold text-xl mt-4">
            Unique Agent Pairs
          </h3>

          <p class="text-sm leading-6 mt-3 text-purple-800 dark:text-purple-200">
            Every unique pair of executive agents is compared.
          </p>

        </div>

        <div class="bg-green-100 dark:bg-green-950 rounded-3xl p-8 text-center">

          <div class="text-5xl font-bold text-green-700 dark:text-green-300">
            0
          </div>

          <h3 class="font-bold text-xl mt-4">
            Additional AI Calls
          </h3>

          <p class="text-sm leading-6 mt-3 text-green-800 dark:text-green-200">
            The scoring calculation runs locally using Python.
          </p>

        </div>

      </div>

      <div class="mt-8 bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl p-6 sm:p-10">

        <h3 class="text-2xl font-bold text-center mb-8">
          Scoring Formula
        </h3>

        <div class="space-y-5">

          <div class="bg-white dark:bg-slate-800 rounded-2xl p-6 text-center">

            <p class="font-semibold text-slate-500 dark:text-slate-400">
              Total Unique Agent Pairs
            </p>

            <p class="text-xl sm:text-3xl font-bold mt-4">
              n × (n − 1) ÷ 2
            </p>

            <p class="mt-3 text-blue-600 dark:text-blue-400 font-semibold">
              8 × 7 ÷ 2 = 28 pairs
            </p>

          </div>

          <div class="bg-green-50 dark:bg-green-950 rounded-2xl p-6 text-center">

            <h4 class="text-xl font-bold text-green-700 dark:text-green-300">
              Stance Agreement
            </h4>

            <p class="text-lg sm:text-2xl font-semibold mt-4">
              (Matching Pairs ÷ Total Pairs) × 100
            </p>

          </div>

          <div class="bg-pink-50 dark:bg-pink-950 rounded-2xl p-6 text-center">

            <h4 class="text-xl font-bold text-pink-700 dark:text-pink-300">
              Stance Disagreement
            </h4>

            <p class="text-lg sm:text-2xl font-semibold mt-4">
              100 − Stance Agreement
            </p>

          </div>

        </div>

        <p class="mt-6 text-center text-sm text-slate-500 dark:text-slate-400">

          Agreement is rounded to the nearest whole percentage.
          Disagreement is calculated as its complement.

        </p>

        <p class="mt-3 text-center text-sm break-all font-mono text-blue-600 dark:text-blue-400">
          Scoring Method: pairwise_stance_v2
        </p>

      </div>

    </section>


    <!-- Scoring Example -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <h2 class="text-3xl sm:text-4xl font-bold text-center mb-4">
        Example Executive Board Analysis
      </h2>

      <p class="text-center text-slate-500 dark:text-slate-400 mb-10">
        An illustrative example of eight executive agent positions.
      </p>

      <div class="bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl p-6 sm:p-8">

        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">

          <div class="bg-green-100 dark:bg-green-950 rounded-2xl p-5 text-center">

            <div class="text-3xl">✅</div>

            <p class="text-4xl font-bold text-green-700 dark:text-green-300 mt-3">
              2/8
            </p>

            <p class="font-semibold mt-2">Proceed</p>

            <p class="text-sm mt-2">25%</p>

          </div>

          <div class="bg-amber-100 dark:bg-amber-950 rounded-2xl p-5 text-center">

            <div class="text-3xl">⚠️</div>

            <p class="text-4xl font-bold text-amber-700 dark:text-amber-300 mt-3">
              5/8
            </p>

            <p class="font-semibold mt-2">Conditional</p>

            <p class="text-sm mt-2">62.5%</p>

          </div>

          <div class="bg-red-100 dark:bg-red-950 rounded-2xl p-5 text-center">

            <div class="text-3xl">❌</div>

            <p class="text-4xl font-bold text-red-700 dark:text-red-300 mt-3">
              1/8
            </p>

            <p class="font-semibold mt-2">Do Not Proceed</p>

            <p class="text-sm mt-2">12.5%</p>

          </div>

          <div class="bg-slate-200 dark:bg-slate-800 rounded-2xl p-5 text-center">

            <div class="text-3xl">❓</div>

            <p class="text-4xl font-bold mt-3">
              0/8
            </p>

            <p class="font-semibold mt-2">
              Insufficient Information
            </p>

            <p class="text-sm mt-2">0%</p>

          </div>

        </div>


        <!-- Voting Distribution Bar -->

        <div
          role="img"
          aria-label="Example voting distribution: 25 percent Proceed, 62.5 percent Conditional, 12.5 percent Do Not Proceed"
          class="flex h-5 rounded-full overflow-hidden mt-8"
        >

          <div
            class="bg-green-600"
            style="width: 25%"
          ></div>

          <div
            class="bg-amber-500"
            style="width: 62.5%"
          ></div>

          <div
            class="bg-red-600"
            style="width: 12.5%"
          ></div>

        </div>


        <!-- Example Calculation -->

        <div class="bg-white dark:bg-slate-800 rounded-2xl p-6 mt-8">

          <h3 class="text-xl font-bold mb-5">
            Calculation Breakdown
          </h3>

          <div class="space-y-4">

            <div class="flex justify-between items-center gap-4">

              <span>Matching Proceed pairs</span>

              <span class="font-bold">
                2 × 1 ÷ 2 = 1
              </span>

            </div>

            <div class="flex justify-between items-center gap-4">

              <span>Matching Conditional pairs</span>

              <span class="font-bold">
                5 × 4 ÷ 2 = 10
              </span>

            </div>

            <div class="flex justify-between items-center gap-4">

              <span>Matching Do Not Proceed pairs</span>

              <span class="font-bold">0</span>

            </div>

            <div class="flex justify-between items-center gap-4">

              <span>Matching Insufficient Information pairs</span>

              <span class="font-bold">0</span>

            </div>

            <div class="border-t border-slate-200 dark:border-slate-700 pt-4 flex justify-between gap-4">

              <span class="font-bold">
                Total Matching Pairs
              </span>

              <span class="font-bold text-blue-600 dark:text-blue-400">
                11 / 28
              </span>

            </div>

          </div>

        </div>


        <!-- Example Scores -->

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-6 mt-8">

          <div class="bg-green-100 dark:bg-green-950 rounded-3xl p-8 text-center">

            <div class="text-4xl">🤝</div>

            <h3 class="text-xl font-bold mt-4">
              Stance Agreement
            </h3>

            <p class="text-6xl font-bold text-green-700 dark:text-green-300 mt-4">
              39%
            </p>

            <p class="text-sm mt-4">
              11 ÷ 28 × 100, rounded
            </p>

          </div>

          <div class="bg-pink-100 dark:bg-pink-950 rounded-3xl p-8 text-center">

            <div class="text-4xl">⚔️</div>

            <h3 class="text-xl font-bold mt-4">
              Stance Disagreement
            </h3>

            <p class="text-6xl font-bold text-pink-700 dark:text-pink-300 mt-4">
              61%
            </p>

            <p class="text-sm mt-4">
              100 − 39
            </p>

          </div>

        </div>

        <p class="text-sm text-center text-slate-500 dark:text-slate-400 mt-6">

          This example is for educational purposes.
          It is not a live AI analysis.

        </p>

      </div>

    </section>


    <!-- Scoring Scenarios -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <h2 class="text-3xl sm:text-4xl font-bold text-center mb-4">
        Understanding Different Board Outcomes
      </h2>

      <p class="text-center text-slate-500 dark:text-slate-400 mb-10">

        High agreement does not necessarily mean that
        a proposal has been approved.

      </p>

      <div class="overflow-x-auto rounded-2xl border border-slate-200 dark:border-slate-800">

        <table class="w-full text-left text-sm">

          <thead class="bg-slate-200 dark:bg-slate-800">

            <tr>

              <th scope="col" class="p-4">
                Executive Board Positions
              </th>

              <th scope="col" class="p-4">
                Agreement
              </th>

              <th scope="col" class="p-4">
                Disagreement
              </th>

            </tr>

          </thead>

          <tbody>

            <tr
              v-for="example in scoringExamples"
              :key="example.scenario"
              class="border-t border-slate-200 dark:border-slate-800"
            >

              <td class="p-4 leading-6">
                {{ example.scenario }}
              </td>

              <td class="p-4 font-bold text-green-700 dark:text-green-400">
                {{ example.agreement }}
              </td>

              <td class="p-4 font-bold text-pink-700 dark:text-pink-400">
                {{ example.disagreement }}
              </td>

            </tr>

          </tbody>

        </table>

      </div>

      <div class="mt-6 bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-900 rounded-2xl p-6">

        <h3 class="text-xl font-bold text-amber-800 dark:text-amber-300 mb-4">
          Important Scoring Limitations
        </h3>

        <ul class="list-disc pl-5 space-y-3 text-sm leading-7 text-amber-900 dark:text-amber-200">

          <li>
            Unanimous approval, rejection, conditional approval
            or uncertainty can each produce 100% stance agreement.
          </li>

          <li>
            Agreement measures identical stance labels,
            not the quality or accuracy of a decision.
          </li>

          <li>
            Different stance categories are treated as equally
            different. The algorithm does not measure the
            severity of disagreements.
          </li>

          <li>
            Agents with matching stance labels may recommend
            different implementation conditions.
          </li>

          <li>
            AI agents are simulated professional perspectives,
            not independent human experts.
          </li>

          <li>
            Scores are not probabilities of business success,
            statistical confidence measurements or guarantees.
          </li>

          <li>
            Missing or invalid stance information results
            in unavailable scores rather than fabricated values.
          </li>

        </ul>

      </div>

    </section>


    <!-- Versioned History Analytics -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <h2 class="text-3xl sm:text-4xl font-bold text-center mb-10">
        Versioned Decision History
      </h2>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">

        <div class="bg-green-100 dark:bg-green-950 rounded-3xl p-7">

          <div class="text-4xl">📊</div>

          <h3 class="text-xl font-bold mt-4 mb-3">
            Current Scoring
          </h3>

          <p class="text-sm leading-7">

            New analyses use Pairwise Stance Agreement v2.
            Only records containing valid current scores
            contribute to current historical averages.

          </p>

        </div>

        <div class="bg-slate-100 dark:bg-slate-900 rounded-3xl p-7 border border-slate-200 dark:border-slate-800">

          <div class="text-4xl">🕒</div>

          <h3 class="text-xl font-bold mt-4 mb-3">
            Legacy Records
          </h3>

          <p class="text-sm leading-7">

            Older session-owned records without a scoring
            version are labelled as legacy or unversioned.

            Their previous scores are retained but excluded
            from current stance-agreement averages.

          </p>

        </div>

        <div class="bg-amber-100 dark:bg-amber-950 rounded-3xl p-7">

          <div class="text-4xl">❓</div>

          <h3 class="text-xl font-bold mt-4 mb-3">
            Unavailable Scores
          </h3>

          <p class="text-sm leading-7">

            Analyses with missing or invalid scoring
            information display N/A.

            These records remain accessible to their
            browser-session owner but do not affect averages.

          </p>

        </div>

      </div>

      <p class="text-sm leading-7 text-center text-slate-500 dark:text-slate-400 mt-6">

        The History page displays up to the latest 50
        session-owned records. Its averages are based on
        eligible records within that returned history.

      </p>

    </section>


    <!-- Core Platform Features -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <h2 class="text-3xl sm:text-4xl font-bold text-center mb-10">
        Core Platform Features
      </h2>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">

        <div
          v-for="feature in features"
          :key="feature.title"
          class="flex items-start gap-4 bg-slate-100 dark:bg-slate-900 rounded-2xl p-6 border border-slate-200 dark:border-slate-800"
        >

          <div class="text-3xl shrink-0">
            {{ feature.icon }}
          </div>

          <div>

            <h3 class="text-xl font-bold mb-3">
              {{ feature.title }}
            </h3>

            <p class="text-sm leading-7 text-slate-600 dark:text-slate-300">
              {{ feature.description }}
            </p>

          </div>

        </div>

      </div>

    </section>


    <!-- Technology Stack -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <h2 class="text-3xl sm:text-4xl font-bold text-center mb-4">
        Technology Stack
      </h2>

      <p class="text-center text-slate-500 dark:text-slate-400 mb-10">
        Built with accessible, portable and cost-efficient technologies.
      </p>

      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-6">

        <div
          v-for="stack in technologyStack"
          :key="stack.category"
          class="bg-slate-100 dark:bg-slate-900 rounded-2xl p-6 border border-slate-200 dark:border-slate-800"
        >

          <div class="text-4xl mb-4">
            {{ stack.icon }}
          </div>

          <h3 class="text-xl font-bold mb-5">
            {{ stack.category }}
          </h3>

          <ul class="space-y-3">

            <li
              v-for="technology in stack.technologies"
              :key="technology"
              class="flex items-start gap-2 text-sm text-slate-600 dark:text-slate-300"
            >

              <span
                class="text-green-600 dark:text-green-400 font-bold"
                aria-hidden="true"
              >
                ✓
              </span>

              <span class="break-words">
                {{ technology }}
              </span>

            </li>

          </ul>

        </div>

      </div>

    </section>


    <!-- Engineering Verification -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <div class="bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl p-8 sm:p-12">

        <h2 class="text-3xl sm:text-4xl font-bold text-center">
          Engineering & Reliability
        </h2>

        <p class="max-w-3xl mx-auto text-center text-slate-500 dark:text-slate-400 mt-5 leading-7">

          WarRoom AI uses automated testing to verify backend
          functionality, scoring consistency, privacy isolation
          and security controls.

        </p>

        <div class="grid grid-cols-1 sm:grid-cols-3 gap-6 mt-10 text-center">

          <div class="bg-white dark:bg-slate-800 rounded-2xl p-6">

            <p class="text-5xl font-bold text-green-600 dark:text-green-400">
              90
            </p>

            <p class="font-semibold mt-4">
              Backend Test Checks Passed
            </p>

          </div>

          <div class="bg-white dark:bg-slate-800 rounded-2xl p-6">

            <p class="text-5xl font-bold text-blue-600 dark:text-blue-400">
              10
            </p>

            <p class="font-semibold mt-4">
              Automated Test Suites
            </p>

          </div>

          <div class="bg-white dark:bg-slate-800 rounded-2xl p-6">

            <p class="text-5xl font-bold text-purple-600 dark:text-purple-400">
              3
            </p>

            <p class="font-semibold mt-4">
              Configured AI Providers
            </p>

          </div>

        </div>

        <p class="text-center text-sm text-slate-500 dark:text-slate-400 mt-7 leading-7">

          These figures reflect the local backend regression test
          run completed on December 3, 2026. AI inference and
          Turnstile responses were mocked during automated tests.
          Database privacy tests used a temporary MongoDB collection.

          Automated tests do not guarantee production availability,
          complete security or AI-generated factual accuracy.

        </p>

      </div>

    </section>


    <!-- Potential Use Cases -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <h2 class="text-3xl sm:text-4xl font-bold text-center mb-10">
        Who Can Benefit?
      </h2>

      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">

        <div
          v-for="useCase in useCases"
          :key="useCase.name"
          class="bg-slate-100 dark:bg-slate-900 rounded-2xl p-6 border border-slate-200 dark:border-slate-800"
        >

          <div class="text-4xl mb-4">
            {{ useCase.icon }}
          </div>

          <h3 class="text-xl font-bold mb-3">
            {{ useCase.name }}
          </h3>

          <p class="text-sm leading-7 text-slate-600 dark:text-slate-300">
            {{ useCase.description }}
          </p>

        </div>

      </div>

    </section>


    <!-- Cost-Efficient Architecture -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <div class="bg-gradient-to-r from-green-700 to-emerald-800 text-white rounded-3xl p-8 sm:p-12 text-center">

        <h2 class="text-3xl sm:text-4xl font-bold">
          Built for Accessible Innovation
        </h2>

        <p class="text-5xl sm:text-6xl font-bold mt-7">
          ₹0
        </p>

        <p class="text-xl font-semibold mt-3">
          Target Monthly Infrastructure Cost
        </p>

        <p class="max-w-3xl mx-auto leading-8 mt-6">

          WarRoom AI is designed around free-tier cloud services,
          open-source technologies, local knowledge retrieval
          and responsible resource consumption.

          Executive stance extraction and agreement calculations
          run locally in Python without requiring additional
          AI inference.

          Its planned containerized deployment is intended to
          support future infrastructure migration.

        </p>

        <div class="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-8">

          <div class="bg-white/10 rounded-2xl p-5">

            <p class="text-3xl font-bold">8</p>

            <p class="text-sm mt-2">
              Executive Agents
            </p>

          </div>

          <div class="bg-white/10 rounded-2xl p-5">

            <p class="text-3xl font-bold">1</p>

            <p class="text-sm mt-2">
              AI Board Moderator
            </p>

          </div>

          <div class="bg-white/10 rounded-2xl p-5">

            <p class="text-3xl font-bold">9</p>

            <p class="text-sm mt-2">
              Normal AI Calls per Analysis
            </p>

          </div>

        </div>

        <p class="text-sm text-green-100 mt-6 leading-7">

          Nine AI inference calls are normally required when
          no provider fallback is needed.

          Provider failures may increase the number of attempted
          requests. Zero-cost operation is subject to service
          availability, free-tier allowances, policies and usage limits.

        </p>

      </div>

    </section>


    <!-- Responsible AI and Privacy -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <h2 class="text-3xl sm:text-4xl font-bold text-center mb-10">
        Responsible AI, Security &amp; Privacy
      </h2>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">

        <div class="bg-slate-100 dark:bg-slate-900 rounded-3xl p-8 border border-slate-200 dark:border-slate-800">

          <h3 class="text-2xl font-bold mb-5">
            🔒 Security &amp; Data Privacy
          </h3>

          <ul class="space-y-4 leading-7 text-slate-600 dark:text-slate-300">

            <li>✓ Cloudflare Turnstile bot protection.</li>

            <li>✓ Server-side request validation.</li>

            <li>✓ Signed and HttpOnly Flask session cookies.</li>

            <li>✓ Session-based decision history isolation.</li>

            <li>✓ Atomic MongoDB daily usage protection.</li>

            <li>✓ Environment-based API credential management.</li>

            <li>✓ Server-generated scoring metadata.</li>

            <li>✓ Private API response cache protection.</li>

          </ul>

        </div>

        <div class="bg-slate-100 dark:bg-slate-900 rounded-3xl p-8 border border-slate-200 dark:border-slate-800">

          <h3 class="text-2xl font-bold mb-5">
            🤝 Responsible AI Principles
          </h3>

          <ul class="space-y-4 leading-7 text-slate-600 dark:text-slate-300">

            <li>✓ Multiple perspectives for human consideration.</li>

            <li>✓ Ethical and sustainability considerations.</li>

            <li>✓ Transparent scoring methodology.</li>

            <li>✓ Human oversight of strategic decisions.</li>

            <li>✓ Explicit handling of uncertainty.</li>

            <li>✓ No fabricated scores for missing stances.</li>

            <li>✓ No requirement for account registration.</li>

            <li>✓ Clear acknowledgement of AI limitations.</li>

          </ul>

        </div>

      </div>

      <div class="mt-6 bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-900 rounded-2xl p-6">

        <h3 class="text-lg font-bold text-amber-800 dark:text-amber-300 mb-3">
          Important Disclaimer
        </h3>

        <p class="text-sm leading-7 text-amber-900 dark:text-amber-200">

          WarRoom AI is an AI-assisted decision-support platform.

          Generated recommendations may contain inaccuracies,
          incomplete information, unsupported claims or biases.

          Agreement and disagreement scores reflect matching
          AI-generated stance labels, not factual correctness,
          statistical confidence or professional validation.

          The platform does not replace qualified financial,
          legal, medical or other professional advice.

        </p>

        <p class="text-sm leading-7 text-amber-900 dark:text-amber-200 mt-4">

          Submitted decisions and relevant analysis content are
          processed by external AI providers. Completed analyses
          are stored in MongoDB Atlas.

          Avoid submitting confidential business information,
          passwords, financial credentials or sensitive personal data.

        </p>

        <p class="text-sm leading-7 text-amber-900 dark:text-amber-200 mt-4">

          Browser-session isolation does not provide end-to-end
          encryption or account-based identity verification.

          People sharing the same browser session may access
          its decision history. Clearing browser cookies may
          remove access to previously stored decisions without
          deleting those records from the database.

          Voice recognition may use browser or device
          speech-processing services.

        </p>

      </div>

    </section>


    <!-- Creator Section -->

    <section class="max-w-7xl mx-auto px-4 py-12">

      <div class="bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl p-8 sm:p-12 text-center">

        <div class="text-6xl">👨‍💻</div>

        <p class="text-sm text-blue-600 dark:text-blue-400 font-semibold uppercase tracking-widest mt-5">
          Creator &amp; Developer
        </p>

        <h2 class="text-3xl sm:text-4xl font-bold mt-4">
          Chaitanya Sunil Sharma
        </h2>

        <p class="text-lg text-slate-600 dark:text-slate-300 leading-8 mt-5">
          Information Technology Engineer
        </p>

        <p class="text-slate-600 dark:text-slate-300 leading-8">
          Community Builder &amp; AI Enthusiast
        </p>

        <p class="max-w-2xl mx-auto text-slate-500 dark:text-slate-400 leading-7 mt-5">

          Passionate about artificial intelligence, cloud computing,
          accessible technology, developer communities and building
          meaningful technology solutions.

        </p>

        <div class="flex flex-wrap justify-center gap-4 mt-8">

          <a
            href="https://github.com/CS949"
            target="_blank"
            rel="noopener noreferrer"
            class="bg-slate-800 hover:bg-slate-700 text-white font-semibold px-6 py-3 rounded-xl transition"
          >
            GitHub Profile
          </a>

          <a
            href="https://github.com/CS949/WarRoom-AI"
            target="_blank"
            rel="noopener noreferrer"
            class="bg-blue-600 hover:bg-blue-700 text-white font-semibold px-6 py-3 rounded-xl transition"
          >
            View Project Repository
          </a>

        </div>

      </div>

    </section>


    <!-- Call to Action -->

    <section class="max-w-7xl mx-auto px-4 pt-8 pb-20 text-center">

      <h2 class="text-3xl sm:text-4xl font-bold">
        Your Virtual Executive Board Awaits
      </h2>

      <p class="text-slate-500 dark:text-slate-400 mt-4">

        Explore different perspectives. Identify opportunities
        and risks. Understand executive positions and make
        more informed decisions.

      </p>

      <a
        href="/"
        class="inline-block mt-7 bg-blue-600 hover:bg-blue-700 text-white font-semibold px-8 py-4 rounded-2xl transition"
      >
        Start Executive Debate
      </a>

    </section>

    <Footer />

  </div>

</template>
