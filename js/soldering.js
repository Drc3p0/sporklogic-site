// Start muted loops only when the matching demonstration is on screen.
if ("IntersectionObserver" in window) {
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const observer = new IntersectionObserver(entries => {
    for (const {target: video, isIntersecting} of entries) {
      if (!isIntersecting) video.pause();
      else if (!reduced.matches) video.play().catch(() => {
        // Native playback controls remain available if autoplay is blocked.
      });
    }
  });
  document.querySelectorAll("video[data-solder]").forEach(video => observer.observe(video));
}
