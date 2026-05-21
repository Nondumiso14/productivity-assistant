<!--
  APP.VUE — The root component
  Every Vue app has one root component.
  Think of it like the frame of a house — everything else
  goes inside it.

  <RouterView> is where Vue puts the current page component.
  When you go to / it shows LoginView.
  When you go to /chat it shows ChatView.
-->
<template>
  <RouterView />
</template>

<script setup>
import { RouterView } from 'vue-router'
</script>