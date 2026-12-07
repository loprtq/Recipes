<script>
  function colorRecipeCards() {
    document.querySelectorAll(".quarto-grid-item").forEach(function (item) {
      var wrapper = item.closest(".g-col-1");
      var encodedCategories = wrapper && wrapper.getAttribute("data-categories");
      if (!encodedCategories) {
        return;
      }

      var text = "";
      try {
        text = decodeURIComponent(atob(encodedCategories));
      } catch (error) {
        return;
      }

      var categoryCards = {
        "Brød og bagværk": "category-bread-card",
        "Desserter og søde sager": "category-dessert-card",
        "Småkager": "category-cookie-card",
        "Supper og gryderetter": "category-soup-card",
        "Kødretter": "category-meat-card",
        "Fisk og skaldyr": "category-fish-card",
        "Vegetarretter": "category-vegetarian-card",
        "Pasta-, ris-, og nudelretter": "category-pasta-card",
        "Salater og kolde retter": "category-salad-card",
        "Saucer, dips og dressinger": "category-sauce-card",
        "Drikkevarer": "category-drink-card"
      };

      item.classList.add(categoryCards[text] || "category-default-card");
    });
  }

  document.addEventListener("DOMContentLoaded", colorRecipeCards);
  document.addEventListener("DOMContentLoaded", moveCategoriesAboveCards);

  function improveListingControls() {
    var sortSelect = document.querySelector("#listing-listing-sort");
    var filterInput = document.querySelector("#listing-listing-filter, .quarto-listing-filter input, .listing-actions-group input");
    var categoryTitle = document.querySelector(".quarto-listing-category-title");
    var listing = window["quarto-listings"] &&
      window["quarto-listings"]["listing-listing"];

    if (listing && listing.pagination) {
      listing.pagination.innerWindow = 4;
      listing.update();
    }

    if (sortSelect) {
      sortSelect.setAttribute("aria-label", "Sorter opskrifter");
      Array.from(sortSelect.options).forEach(function (option) {
        if (option.textContent.trim() === "Order By") {
          option.textContent = "Sorter";
        } else if (option.textContent.trim() === "Title") {
          option.textContent = "Titel";
        } else if (option.textContent.trim() === "Default") {
          option.textContent = "Standard";
        }
      });
    }

    if (filterInput) {
      filterInput.setAttribute("aria-label", "Søg opskrifter");
      filterInput.setAttribute("placeholder", "Søg opskrifter");
      filterInput.addEventListener("input", function () {
        var listing = window["quarto-listings"] &&
          window["quarto-listings"]["listing-listing"];

        if (listing) {
          enableSummarySearch();
          listing.searchColumns = [
            "listing-title",
            "listing-summary",
            "listing-description"
          ];
          listing.search(filterInput.value);
        }
      });
    }

    if (categoryTitle && categoryTitle.textContent.trim() === "Categories") {
      categoryTitle.textContent = "Kategorier";
    }
  }

  document.addEventListener("DOMContentLoaded", improveListingControls);

  function enableSummarySearch() {
    var listing = window["quarto-listings"] &&
      window["quarto-listings"]["listing-listing"];

    if (listing) {
      document.querySelectorAll(".quarto-grid-item").forEach(function (item) {
        var wrapper = item.closest(".g-col-1");
        var summaryCell = item.querySelector("table td:last-child");
        if (!wrapper || !summaryCell) {
          return;
        }

        var listItem = listing.items.find(function (candidate) {
          return candidate.elm === wrapper;
        });

        if (listItem) {
          listItem.values({
            "listing-summary": summaryCell.textContent.trim()
          });
        }
      });

      listing.searchColumns = [
        "listing-title",
        "listing-summary",
        "listing-description"
      ];
    }
  }

  document.addEventListener("DOMContentLoaded", enableSummarySearch);

  function moveCategoriesAboveCards() {
    var content = document.querySelector("#quarto-document-content");
    var categorySidebar = document.querySelector("#quarto-margin-sidebar");
    var listing = document.querySelector("#listing-listing");

    if (content && categorySidebar && listing) {
      categorySidebar.classList.add("category-layout-top");
      content.insertBefore(categorySidebar, listing);
    }
  }

  new MutationObserver(function () {
    colorRecipeCards();
  }).observe(document.body, {
    childList: true,
    subtree: true
  });
</script>
