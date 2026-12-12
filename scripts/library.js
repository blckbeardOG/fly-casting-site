const filterBar = document.getElementById('filter-bar');
const searchInput = document.getElementById('search-input');
const resultCount = document.getElementById('result-count');
const emptyState = document.getElementById('empty-state');
const cards = [...document.querySelectorAll('#lesson-grid .resource-card')];
let currentCategory = 'All';

function renderFilters() {
  const categories = [...new Set(cards.map(card => card.dataset.category).filter(Boolean))]
    .sort((left, right) => left.localeCompare(right));

  const buttons = ['All', ...categories].map(category => {
    const isActive = category === currentCategory;
    const button = document.createElement('button');
    button.type = 'button';
    button.dataset.filter = category;
    button.className = `filter-btn${isActive ? ' is-active' : ''}`;
    button.setAttribute('aria-pressed', String(isActive));
    button.textContent = category;
    return button;
  });
  filterBar.replaceChildren(...buttons);
}

function filterCards() {
  const query = searchInput.value.trim().toLowerCase();
  let visibleCount = 0;

  cards.forEach(card => {
    const matchesCategory = currentCategory === 'All' || card.dataset.category === currentCategory;
    const matchesQuery = !query || card.dataset.search.includes(query);
    card.hidden = !(matchesCategory && matchesQuery);
    if (!card.hidden) visibleCount += 1;
  });

  resultCount.textContent = `Showing ${visibleCount} of ${cards.length} resources`;
  emptyState.hidden = visibleCount > 0;
}

filterBar.addEventListener('click', event => {
  const button = event.target.closest('.filter-btn');
  if (!button) return;

  currentCategory = button.dataset.filter;
  renderFilters();
  filterCards();
});

searchInput.addEventListener('input', filterCards);

renderFilters();
filterCards();
