import { onBeforeUnmount, onMounted, ref } from 'vue'

// The strip repeats three times, with the middle copy as the starting point.
export function usePhotoGallery(count, initialIndex = () => 0) {
  const gallery = ref(null)
  const active = ref(0)
  const paused = ref(window.matchMedia('(prefers-reduced-motion: reduce)').matches)
  let advanceTimer
  let settleTimer

  function centerPhoto(index, behavior = 'instant') {
    const strip = gallery.value
    const photo = strip.children[index]
    strip.scrollTo({ left: photo.offsetLeft + (photo.offsetWidth - strip.clientWidth) / 2, behavior })
    active.value = index % count
  }

  function recenterGallery() {
    const strip = gallery.value
    const center = strip.scrollLeft + strip.clientWidth / 2
    // Portrait and landscape photos have different distances between their centers.
    const distances = Array.from(strip.children, photo =>
      Math.abs(photo.offsetLeft + photo.offsetWidth / 2 - center),
    )
    const nearest = distances.indexOf(Math.min(...distances))
    active.value = nearest % count
    if (nearest !== count + active.value) centerPhoto(count + active.value)
  }

  function scheduleAdvance() {
    window.clearTimeout(advanceTimer)
    if (!paused.value) advanceTimer = window.setTimeout(() => moveGallery(1), 3000)
  }

  function onScroll() {
    window.clearTimeout(settleTimer)
    settleTimer = window.setTimeout(recenterGallery, 100)
    scheduleAdvance()
  }

  function moveGallery(direction) {
    recenterGallery()
    centerPhoto(count + active.value + direction, 'auto')
    scheduleAdvance()
  }

  function togglePlayback() {
    paused.value = !paused.value
    scheduleAdvance()
  }

  onMounted(() => {
    centerPhoto(count + initialIndex(gallery.value.clientWidth))
    scheduleAdvance()
  })

  onBeforeUnmount(() => {
    window.clearTimeout(advanceTimer)
    window.clearTimeout(settleTimer)
  })

  return { gallery, active, paused, onScroll, moveGallery, togglePlayback }
}
