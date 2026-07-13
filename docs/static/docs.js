(function () {
  const searchInput = document.getElementById("command-search");
  const statusFilter = document.getElementById("status-filter");
  const visibleCount = document.getElementById("visible-count");
  const cards = Array.from(document.querySelectorAll(".command-card"));
  const sections = Array.from(document.querySelectorAll(".domain-section"));

  function update() {
    const query = (searchInput && searchInput.value ? searchInput.value : "").trim().toLowerCase();
    const status = statusFilter && statusFilter.value ? statusFilter.value : "all";
    let visibleCards = 0;

    cards.forEach(function (card) {
      const cardStatus = (card.getAttribute("data-status") || "").toLowerCase();
      const searchText = (card.getAttribute("data-search") || "").toLowerCase();
      const matchesStatus = status === "all" || cardStatus === status;
      const matchesQuery = !query || searchText.indexOf(query) !== -1;
      const show = matchesStatus && matchesQuery;
      card.hidden = !show;
      if (show) {
        visibleCards += 1;
      }
    });

    sections.forEach(function (section) {
      const hasVisibleCards = section.querySelector(".command-card:not([hidden])") !== null;
      section.hidden = !hasVisibleCards;
    });

    if (visibleCount) {
      visibleCount.textContent = visibleCards + " visible";
    }
  }

  if (searchInput) {
    searchInput.addEventListener("input", update);
  }

  if (statusFilter) {
    statusFilter.addEventListener("change", update);
  }

  update();
})();
