<script>

let turnstileLoadPromise = null;

function loadTurnstile() {

  if (turnstileLoadPromise) {

    return turnstileLoadPromise;

  }

  if (window.turnstile?.render) {

    return Promise.resolve(window.turnstile);

  }

  turnstileLoadPromise = new Promise(
    (resolve, reject) => {

      // Cloudflare calls this after initialization

      window.onWarRoomTurnstileLoad = () => {

        resolve(window.turnstile);

      };

      const script = document.createElement("script");

      script.id = "cloudflare-turnstile-script";

      script.src =
        "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=onWarRoomTurnstileLoad";

      script.async = true;

      script.onerror = () => {

        script.remove();

        turnstileLoadPromise = null;

        reject(
          new Error("Unable to load Cloudflare Turnstile.")
        );

      };

      document.head.appendChild(script);

    }
  );

  return turnstileLoadPromise;

}

</script>


<script setup>

import {
  ref,
  onMounted,
  onBeforeUnmount
} from "vue";


const emit = defineEmits(["verified"]);

const widgetContainer = ref(null);

const errorMessage = ref("");

const widgetLoading = ref(true);

const isVerified = ref(false);

// Cloudflare Turnstile site key
const siteKey = import.meta.env.VITE_TURNSTILE_SITE_KEY;

let widgetId = null;

let active = true;

let initializing = false;


const initializeWidget = async () => {

  if (
    !active ||
    initializing ||
    widgetId !== null
  ) {

    return;

  }

  if (!siteKey) {

    widgetLoading.value = false;

    errorMessage.value =
      "Security configuration is missing.";

    return;

  }

  initializing = true;

  widgetLoading.value = true;

  errorMessage.value = "";

  isVerified.value = false;

  emit("verified", "");

  try {

    // Wait for Cloudflare's onload callback

    const turnstile = await loadTurnstile();

    if (!active || !widgetContainer.value) {

      return;

    }

    widgetId = turnstile.render(

      widgetContainer.value,

      {

        sitekey: siteKey,

        theme: "auto",

        size: "flexible",

        appearance: "always",

        action: "analyze",

        "refresh-expired": "auto",

        retry: "auto",

        // Successful verification

        callback: (token) => {

          if (!active) return;

          errorMessage.value = "";

          isVerified.value = true;

          emit("verified", token);

        },

        // Expired verification

        "expired-callback": () => {

          if (!active) return;

          isVerified.value = false;

          emit("verified", "");

          errorMessage.value =
            "Verification expired. Please verify again.";

        },

        // Verification error

        "error-callback": (errorCode) => {

          if (!active) return;

          isVerified.value = false;

          emit("verified", "");

          errorMessage.value =
  `Security verification failed (Error: ${errorCode}). Please retry.`;

          console.error(
            "Turnstile error:",
            errorCode
          );

        },

        // Verification timeout

        "timeout-callback": () => {

          if (!active) return;

          isVerified.value = false;

          emit("verified", "");

          errorMessage.value =
            "Verification timed out. Please retry.";

        },

        // Unsupported browser

        "unsupported-callback": () => {

          if (!active) return;

          isVerified.value = false;

          emit("verified", "");

          errorMessage.value =
            "Your browser does not support security verification.";

        }

      }

    );

  }

  catch (error) {

    if (!active) return;

    isVerified.value = false;

    emit("verified", "");

    errorMessage.value =
      "Unable to load security verification. Please retry.";

    console.error(
      "Turnstile initialization failed:",
      error.message
    );

  }

  finally {

    initializing = false;

    if (active) {

      widgetLoading.value = false;

    }

  }

};


// Reset the widget after every analysis attempt

const reset = () => {

  emit("verified", "");

  isVerified.value = false;

  errorMessage.value = "";

  if (
    window.turnstile &&
    widgetId !== null
  ) {

    window.turnstile.reset(widgetId);

  } else {

    initializeWidget();

  }

};


// Initialize when Vue loads the component

onMounted(() => {

  initializeWidget();

});


// Remove the widget when leaving the page

onBeforeUnmount(() => {

  active = false;

  if (
    window.turnstile &&
    widgetId !== null
  ) {

    window.turnstile.remove(widgetId);

    widgetId = null;

  }

});


// Allow Home.vue to reset the widget

defineExpose({ reset });

</script>


<template>

  <div class="mt-6">

    <div
      class="text-sm font-semibold mb-3"
    >

      Security Verification

    </div>


    <!-- Loading message -->

    <div

      v-if="widgetLoading"

      role="status"

      class="mb-3 text-sm text-slate-500"

    >

      Loading security verification...

    </div>


    <!-- Cloudflare Turnstile widget -->

    <div

      ref="widgetContainer"

      class="w-full max-w-[350px] min-h-[65px]"

    ></div>


    <!-- Successful verification -->

    <div

      v-if="isVerified"

      role="status"

      class="mt-2 text-sm text-green-600 dark:text-green-400"

    >

      ✓ Security verification completed.

    </div>


    <!-- Verification errors -->

    <div

      v-if="errorMessage"

      role="alert"

      class="mt-3 text-sm text-red-600 dark:text-red-400"

    >

      {{ errorMessage }}

      <button

        type="button"

        class="ml-2 font-semibold underline"

        @click="reset"

      >

        Retry

      </button>

    </div>

  </div>

</template>
