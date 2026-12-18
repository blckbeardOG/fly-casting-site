function initializeApproachCarousel() {
  const carousel = document.getElementById('approach-carousel');
  const image = document.getElementById('approach-image');
  const toggleButton = document.getElementById('approach-toggle');
  const photos = [
    { src: 'assets/approach/approach-01.jpg', alt: 'Fly-casting group practicing on a grassy field.', position: '50% 52%' },
    { src: 'assets/approach/approach-02.jpg', alt: 'Fly-casting lesson beside a pond.', position: '50% 48%' },
    { src: 'assets/approach/approach-03.jpg', alt: 'Coach demonstrating a cast beside a lake while a student watches.', position: '50% 46%' },
    { src: 'assets/approach/approach-04.jpg', alt: 'Instructor demonstrating fly casting to a group on grass.', position: '50% 30%' },
    { src: 'assets/approach/approach-05.jpg', alt: 'Group practicing fly casting together in a grassy field.', position: '50% 58%' }
  ];

  if (!carousel || !image || !toggleButton) return;

  let currentIndex = 0;
  let userPaused = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let pointerInside = false;
  let focusInside = false;
  let isTransitioning = false;
  image.style.objectPosition = photos[currentIndex].position;

  function updateToggleButton() {
    toggleButton.textContent = userPaused ? 'Play' : 'Pause';
    toggleButton.setAttribute('aria-pressed', String(userPaused));
    toggleButton.setAttribute('aria-label', userPaused ? 'Resume photo rotation' : 'Pause photo rotation');
  }

  function showPhoto(nextIndex) {
    if (isTransitioning) return;

    const photo = photos[nextIndex];
    const preload = new Image();
    isTransitioning = true;
    preload.onload = () => {
      image.classList.add('is-fading');
      window.setTimeout(() => {
        image.src = photo.src;
        image.alt = photo.alt;
        image.style.objectPosition = photo.position;
        image.classList.remove('is-fading');
        currentIndex = nextIndex;
        isTransitioning = false;
      }, 300);
    };
    preload.onerror = () => {
      console.error(`Unable to load approach photo: ${photo.src}`);
      isTransitioning = false;
    };
    preload.src = photo.src;
  }

  toggleButton.addEventListener('click', () => {
    userPaused = !userPaused;
    updateToggleButton();
  });
  carousel.addEventListener('mouseenter', () => {
    pointerInside = true;
  });
  carousel.addEventListener('mouseleave', () => {
    pointerInside = false;
  });
  carousel.addEventListener('focusin', () => {
    focusInside = true;
  });
  carousel.addEventListener('focusout', event => {
    if (!carousel.contains(event.relatedTarget)) focusInside = false;
  });

  updateToggleButton();
  window.setInterval(() => {
    if (!userPaused && !pointerInside && !focusInside) {
      showPhoto((currentIndex + 1) % photos.length);
    }
  }, 6000);
}

async function loadFeaturedVideo() {
  const heading = document.getElementById('featured-video-heading');
  const notes = document.getElementById('featured-video-notes');
  const source = document.getElementById('featured-video-source');

  try {
    const response = await fetch('./lessons.json');
    if (!response.ok) throw new Error(`Video data request failed: ${response.status}`);

    const lessons = await response.json();
    if (!Array.isArray(lessons)) throw new Error('Video data must be an array.');

    const videos = lessons.filter(item =>
      item &&
      typeof item.youtube_id === 'string' &&
      /^[A-Za-z0-9_-]{11}$/.test(item.youtube_id)
    );

    if (videos.length === 0) {
      heading.textContent = 'No featured videos yet';
      notes.textContent = 'Visit the library to browse articles and casting resources.';
      source.textContent = '';
      return;
    }

    const storageKey = 'castaway-featured-video-index';
    let index = Math.floor(Math.random() * videos.length);
    let nextIndex = null;
    try {
      nextIndex = sessionStorage.getItem(storageKey);
    } catch (error) {
      console.warn('Featured video rotation storage is unavailable.', error);
    }

    if (nextIndex !== null) {
      const parsedIndex = Number(nextIndex);
      if (Number.isInteger(parsedIndex) && parsedIndex >= 0 && parsedIndex < videos.length) {
        index = parsedIndex;
      }
    }
    try {
      sessionStorage.setItem(storageKey, String((index + 1) % videos.length));
    } catch (error) {
      console.warn('Featured video rotation could not be saved.', error);
    }

    const video = videos[index];
    const player = document.getElementById('featured-player');
    const iframe = document.createElement('iframe');
    iframe.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(video.youtube_id)}`;
    iframe.title = video.title || 'Featured fly-casting video';
    iframe.loading = 'lazy';
    iframe.referrerPolicy = 'strict-origin-when-cross-origin';
    iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
    iframe.allowFullscreen = true;
    player.replaceChildren(iframe);

    heading.textContent = video.title || 'Featured casting video';
    notes.textContent = video.coach_notes || 'Watch a casting demonstration from our casting library.';
    source.textContent = video.source ? `Video courtesy of ${video.source}` : 'Featured video';
  } catch (error) {
    console.error('Unable to load the featured casting video.', error);
    heading.textContent = 'Featured video unavailable';
    notes.textContent = 'Browse the full library for videos, articles, and casting resources.';
    source.textContent = '';
  }
}

initializeApproachCarousel();
loadFeaturedVideo();
