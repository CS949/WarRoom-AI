<script setup>
const currentYear = new Date().getFullYear()
</script>vue


<template>

<footer

aria-label="Footer"

class="bg-slate-900 text-white py-8 mt-12"

>

<div

class="max-w-7xl mx-auto px-4 text-center"

>

<h3

class="text-xl font-bold"

>

WarRoom AI

</h3>

<p

class="mt-2 text-slate-400"

>

Multi-Agent Decision Intelligence Platform powered by Groq, Google Gemini, Cloudflare Workers AI and SQLite RAG.

</p>

<p

class="mt-4 text-sm text-slate-500"

>

<!-- © 2026 WarRoom AI -->
© {{ currentYear }} WarRoom AI

</p>

</div>

</footer>

</template>

