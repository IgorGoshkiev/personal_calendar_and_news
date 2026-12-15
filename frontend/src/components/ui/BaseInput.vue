<script setup lang="ts">
withDefaults(
  defineProps<{
    label?: string
    placeholder?: string
    type?: string
    error?: string
    modelValue?: string | number
    maxlength?: number
    inputClass?: string
  }>(),
  { type: 'text' },
)

defineEmits<{
  'update:modelValue': [value: string]
  keydown: [event: KeyboardEvent]
  enter: [event: KeyboardEvent]
}>()
</script>

<template>
  <label class="block">
    <span v-if="label" class="mb-1 block text-sm font-medium text-slate-700">
      {{ label }}
    </span>
    <input
      :type="type"
      :placeholder="placeholder"
      :value="modelValue"
      :maxlength="maxlength"
      class="w-full rounded-lg border border-slate-300 bg-surface px-3 py-2 text-sm outline-none transition focus:border-brand focus:ring-2 focus:ring-brand/20"
      :class="[error && 'border-red-500', inputClass]"
      @input="$emit('update:modelValue', ($event.target as HTMLInputElement).value)"
      @keydown="$emit('keydown', $event)"
      @keydown.enter="$emit('enter', $event)"
    />
    <span v-if="error" class="mt-1 block text-xs text-red-600">{{ error }}</span>
  </label>
</template>