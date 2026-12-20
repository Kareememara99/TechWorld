
const productsGrid = document.getElementById("productsGrid");
const searchInput = document.getElementById("searchInput");
const searchBtn = document.getElementById("searchBtn");
const sortSelect = document.getElementById("sortSelect");
const resultsCount = document.getElementById("resultsCount");
const categoryFilter = document.getElementById("categoryFilter");

let allProducts = [];
let selectedCategory = "All";
let currentPage = 1;
const pageSize = 24;
let currentFilteredProducts = [];
const pageMode = document.querySelector("main.container")?.dataset.page || "home";
const isHomePage = pageMode === "home";
const WISHLIST_KEY = "techworld_wishlist_v1";
const COMPARE_KEY = "techworld_compare_v1";
let wishlistIds = readIdList(WISHLIST_KEY);
let compareIds = readIdList(COMPARE_KEY);
const paginationControls = document.getElementById("paginationControls");
const pageIndicator = document.getElementById("pageIndicator");
const prevPageButton = document.getElementById("prevPage");
const nextPageButton = document.getElementById("nextPage");
const isAuthenticated = document.querySelector("main.container")?.dataset.authenticated === "true";


function readIdList(key) {
    try { return JSON.parse(localStorage.getItem(key) || "[]").map(Number).filter(Number.isFinite); }
    catch (_) { return []; }
}
function saveIdList(key, values) { localStorage.setItem(key, JSON.stringify(values)); }
function updateSavedCounts() {
    const wish = document.getElementById("wishlistCount");
    const compare = document.getElementById("compareCount");
    if (wish) wish.textContent = wishlistIds.length;
    if (compare) compare.textContent = compareIds.length;
}
function persistSavedProducts() {
    saveIdList(WISHLIST_KEY, wishlistIds);
    saveIdList(COMPARE_KEY, compareIds);
    updateSavedCounts();
    if (isAuthenticated) {
        fetch("/api/saved-products", {
            method: "PUT", headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ wishlist: wishlistIds, compare: compareIds })
        }).then(response => {
            if (!response.ok) throw new Error("Saved lists could not be synchronized.");
            return response.json();
        }).catch(error => console.error(error));
    }
}

async function syncSavedProducts() {
    const ownerKey = "techworld_saved_owner_v1";
    const currentUserId = document.querySelector("main.container")?.dataset.userId || "";
    if (!isAuthenticated) {
        // Avoid showing one account's saved products after that account logs out.
        if (localStorage.getItem(ownerKey)) {
            wishlistIds = []; compareIds = [];
            saveIdList(WISHLIST_KEY, []); saveIdList(COMPARE_KEY, []);
            localStorage.removeItem(ownerKey); updateSavedCounts();
        }
        return;
    }
    try {
        const response = await fetch("/api/saved-products");
        if (!response.ok) return;
        const saved = await response.json();
        const sameAccount = localStorage.getItem(ownerKey) === currentUserId;
        const guestWishlist = localStorage.getItem(ownerKey) ? (sameAccount ? wishlistIds : []) : wishlistIds;
        const guestCompare = localStorage.getItem(ownerKey) ? (sameAccount ? compareIds : []) : compareIds;
        wishlistIds = [...new Set([...(saved.wishlist || []), ...guestWishlist])].map(Number);
        compareIds = [...new Set([...(saved.compare || []), ...guestCompare])].map(Number).slice(0, 3);
        localStorage.setItem(ownerKey, currentUserId);
        persistSavedProducts();
        if (productsGrid) applyFilters(false);
    } catch (error) { console.error("Saved product sync failed:", error); }
}

function toggleSaved(listName, productId) {
    const isWish = listName === "wishlist";
    let ids = isWish ? [...wishlistIds] : [...compareIds];
    if (ids.includes(Number(productId))) ids = ids.filter(id => id !== Number(productId));
    else {
        if (!isWish && ids.length >= 3) { alert("You can compare up to 3 products at a time."); return; }
        ids.push(Number(productId));
    }
    if (isWish) wishlistIds = ids; else compareIds = ids;
    persistSavedProducts();
    if (productsGrid) applyFilters(false);
}

// =========================
// Format Price
// =========================

function formatPrice(price) {
    if (price === null || price === undefined) {
        return "Price unavailable";
    }

    return new Intl.NumberFormat("en-EG", {
        style: "currency",
        currency: "EGP",
        maximumFractionDigits: 0
    }).format(price);
}


// =========================
// Create HTML Elements
// =========================

function createElement(tag, className, text) {
    const element = document.createElement(tag);

    if (className) {
        element.className = className;
    }

    if (text !== undefined) {
        element.textContent = text;
    }

    return element;
}


// =========================
// Product Category Icon
// =========================

function getProductIcon(category) {
    const value = (category || "").toLowerCase();

    if (value.includes("phone") || value.includes("mobile")) return "📱";
    if (value.includes("laptop") || value.includes("computer")) return "💻";
    if (value.includes("tablet")) return "📲";
    if (value.includes("wearable") || value.includes("watch")) return "⌚";
    if (value.includes("audio") || value.includes("headphone")) return "🎧";
    if (value.includes("accessor")) return "🔌";

    return "⚡";
}


// =========================
// Create Product Image
// =========================

function createProductImage(product) {
    const imageContainer = createElement("div", "product-image");

    if (
        product.ImageURL &&
        product.ImageURL.startsWith("https://")
    ) {
        const image = document.createElement("img");

        image.src = product.ImageURL;
        image.alt = product.ProductName || "Product image";
        image.loading = "lazy";

        image.onerror = function () {
            imageContainer.replaceChildren();

            const fallback = createElement(
                "span",
                "",
                getProductIcon(product.Category)
            );

            fallback.style.fontSize = "75px";
            imageContainer.appendChild(fallback);
        };

        imageContainer.appendChild(image);

    } else {
        const icon = createElement(
            "span",
            "",
            getProductIcon(product.Category)
        );

        icon.style.fontSize = "75px";
        imageContainer.appendChild(icon);
    }

    return imageContainer;
}


// =========================
// Create Product Card
// =========================

function uiTranslate(value) {
    const lang = localStorage.getItem("techworld_language") || "en";
    if (lang !== "ar") return value;
    const map = {
        "Electronics":"إلكترونيات", "Stock status unavailable":"حالة المخزون غير متاحة",
        "In Stock":"متوفر", "Low in Stock":"مخزون منخفض", "Out of Stock":"غير متوفر",
        "Wishlist":"قائمة الأمنيات", "♥ Saved":"♥ محفوظ", "♡ Wishlist":"♡ المفضلة",
        "✓ Compare":"✓ مقارنة", "⇄ Compare":"⇄ مقارنة", "All":"الكل",
        "Smartphones":"الهواتف الذكية", "Tablets":"الأجهزة اللوحية", "Laptops":"اللابتوبات",
        "Wearables":"الأجهزة القابلة للارتداء", "Monitors":"الشاشات", "TVs":"التلفزيونات",
        "Desktops":"أجهزة الكمبيوتر", "Styli":"أقلام رقمية", "Actions":"الإجراءات", "Remove":"حذف",
        "Selected for comparison":"تم اختيارها للمقارنة", "Product":"المنتج", "Brand":"العلامة التجارية",
        "Category":"الفئة", "Price":"السعر", "Rating":"التقييم", "Availability":"التوفر"
    };
    return map[value] || value;
}

function createProductCard(product) {
    const card = createElement("div", "product-card");
    card.style.cursor = "pointer";
    card.addEventListener("click", () => { window.location.href = `/product/${product.ProductID}?return_to=${encodeURIComponent(window.location.pathname + window.location.search)}`; });
    const imageContainer = createProductImage(product);
    const info = createElement("div", "product-info");
    const category = createElement("p", "product-category", uiTranslate(product.Category || "Electronics"));
    const name = createElement("h3", "product-name", product.ProductName);
    const brand = createElement("p", "product-brand", product.Brand || "Brand not specified");
    const rating = product.Rating !== null && product.Rating !== undefined ? createElement("p", "product-rating", `★ ${Number(product.Rating).toFixed(1)} `) : null;
    if (rating) rating.appendChild(createElement("span", "", `(${Number(product.ReviewCount || 0).toLocaleString("en-US")} ratings)`));
    const price = createElement("p", "product-price", formatPrice(product.Price));
    const stock = createElement("p", "product-stock", uiTranslate(product.StockStatus || "Stock status unavailable"));
    stock.classList.add(Number(product.StockQuantity) === 0 ? "stock-out" : Number(product.StockQuantity) <= 3 ? "stock-low" : "stock-in");
    if (product.Discount > 0) info.appendChild(createElement("span", "discount-pill", `${product.Discount}% OFF`));
    info.append(category, name, brand);
    if (rating) info.appendChild(rating);
    const priceRow = createElement("div", "price-row");
    priceRow.appendChild(price);
    if (Number(product.Discount || 0) > 0 && Number(product.OriginalPrice || 0) > Number(product.Price || 0)) priceRow.appendChild(createElement("span", "old-price", formatPrice(product.OriginalPrice)));
    info.append(priceRow, stock);
    const actions = createElement("div", "product-card-actions");
    const wish = createElement("button", `save-product-btn ${wishlistIds.includes(Number(product.ProductID)) ? "is-saved" : ""}`, uiTranslate(wishlistIds.includes(Number(product.ProductID)) ? "♥ Saved" : "♡ Wishlist"));
    wish.type = "button"; wish.setAttribute("aria-label", "Add to wishlist");
    wish.addEventListener("click", event => { event.stopPropagation(); toggleSaved("wishlist", product.ProductID); });
    const compare = createElement("button", `save-product-btn ${compareIds.includes(Number(product.ProductID)) ? "is-saved" : ""}`, uiTranslate(compareIds.includes(Number(product.ProductID)) ? "✓ Compare" : "⇄ Compare"));
    compare.type = "button";
    compare.addEventListener("click", event => { event.stopPropagation(); toggleSaved("compare", product.ProductID); });
    actions.append(wish, compare);
    info.appendChild(actions);
    card.append(imageContainer, info);
    return card;
}

// =========================
// Display Products
// =========================

function displayProducts(products) {

    if (!productsGrid) return;
    productsGrid.replaceChildren();

    currentFilteredProducts = products;
    if (pageMode === "compare") {
        let table = document.getElementById("compareSummary");
        if (!table) {
            table = document.createElement("div");
            table.id = "compareSummary";
            productsGrid.parentNode.insertBefore(table, productsGrid);
        }
        table.replaceChildren();
        const selected = allProducts.filter(product => compareIds.includes(Number(product.ProductID)));
        const heading = createElement("h3", "compare-selection-heading", `Selected for comparison (${selected.length}/3)`);
        table.appendChild(heading);
        if (selected.length) {
            const comparison = document.createElement("table");
            comparison.className = "comparison-table";
            const rows = [
                ["Product", p => p.ProductName || "—"],
                ["Brand", p => p.Brand || "—"],
                ["Category", p => p.Category || "—"],
                ["Price", p => formatPrice(p.Price)],
                ["Rating", p => p.Rating == null ? "—" : `★ ${Number(p.Rating).toFixed(1)}`],
                ["Availability", p => p.StockStatus || "—"]
            ];
            const specNames = [...new Set(selected.flatMap(product => (product.Specifications || []).map(spec => spec.Name)))].slice(0, 6);
            specNames.forEach(specName => rows.push([specName, product => {
                const spec = (product.Specifications || []).find(item => item.Name === specName);
                return spec?.Value || "—";
            }]));
            rows.forEach(([label, getter]) => {
                const tr = document.createElement("tr");
                const th = document.createElement("th"); th.textContent = label; tr.appendChild(th);
                selected.forEach(product => {
                    const td = document.createElement("td"); td.textContent = getter(product); tr.appendChild(td);
                });
                comparison.appendChild(tr);
            });
            const removeRow = document.createElement("tr");
            const removeHeading = document.createElement("th"); removeHeading.textContent = "Actions"; removeRow.appendChild(removeHeading);
            selected.forEach(product => {
                const td = document.createElement("td");
                const remove = createElement("button", "compare-remove-btn", "Remove");
                remove.type = "button";
                remove.addEventListener("click", () => toggleSaved("compare", product.ProductID));
                td.appendChild(remove); removeRow.appendChild(td);
            });
            comparison.appendChild(removeRow);
            table.appendChild(comparison);
        } else {
            const note = createElement("p", "saved-empty-note", "Browse the products below and press Compare on up to 3 products to see them side by side.");
            table.appendChild(note);
        }
        const pickerTitle = createElement("h3", "compare-selection-heading", "Browse all products to compare");
        table.appendChild(pickerTitle);
    }
    const homePreviewSize = 8;
    const effectivePageSize = isHomePage ? homePreviewSize : pageSize;
    const totalPages = Math.max(1, Math.ceil(products.length / effectivePageSize));
    currentPage = Math.min(currentPage, totalPages);
    const startIndex = (currentPage - 1) * effectivePageSize;
    const visibleProducts = products.slice(startIndex, startIndex + effectivePageSize);

    if (resultsCount) {
        resultsCount.textContent = isHomePage ? "" : `${products.length} products found · Showing ${products.length ? startIndex + 1 : 0}-${Math.min(startIndex + effectivePageSize, products.length)}`;
    }
    if (paginationControls) {
        paginationControls.hidden = isHomePage || products.length <= effectivePageSize;
        if (pageIndicator) pageIndicator.textContent = `Page ${currentPage} of ${totalPages}`;
        if (prevPageButton) prevPageButton.disabled = currentPage <= 1;
        if (nextPageButton) nextPageButton.disabled = currentPage >= totalPages;
    }

    if (products.length === 0) {

        const message = createElement(
            "p",
            pageMode === "wishlist" ? "saved-empty-note" : "",
            pageMode === "wishlist" ? "Your Wishlist is empty. Browse products and press Wishlist to save your favorites." : "No products found. Try another search."
        );

        if (pageMode === "wishlist") {
            const browse = createElement("a", "hero-btn", "Browse Products");
            browse.href = "/products";
            message.appendChild(document.createTextNode(" "));
            message.appendChild(browse);
        }
        message.style.gridColumn = "1 / -1";
        message.style.textAlign = "center";
        message.style.padding = "40px";
        message.style.color = "#667085";

        productsGrid.appendChild(message);
        return;
    }

    const fragment = document.createDocumentFragment();

    visibleProducts.forEach(product => {
        fragment.appendChild(createProductCard(product));
    });

    productsGrid.appendChild(fragment);
}


// =========================
// Search, Filter and Sorting
// =========================

function applyFilters(resetPage = true) {

    const brandOptions = document.getElementById("brandFilter");
    if (brandOptions && !brandOptions.dataset.ready && Array.isArray(allProducts) && allProducts.length) {
        const names = [...new Set(allProducts.map(p => (p.Brand || "").trim()).filter(Boolean))].sort((a,b) => a.localeCompare(b));
        brandOptions.innerHTML = '<option value="all">All brands</option>' + names.map(name => `<option value="${name.toLowerCase().replace(/&/g,'&amp;').replace(/"/g,'&quot;')}">${name}</option>`).join('');
        brandOptions.dataset.ready = "1";
    }

    const searchTerm = (searchInput?.value || "")
        .trim()
        .toLowerCase();

    let filteredProducts = allProducts.filter(product => {

        const matchesSearch =
            (product.ProductName || "").toLowerCase().includes(searchTerm) ||
            (product.Brand || "").toLowerCase().includes(searchTerm) ||
            (product.Category || "").toLowerCase().includes(searchTerm) ||
            (product.Description || "").toLowerCase().includes(searchTerm);

        const matchesCategory =
            selectedCategory === "All" ||
            (product.Category || "").trim().toLowerCase() === selectedCategory.trim().toLowerCase();
        const brandFilter = document.getElementById("brandFilter");
        const stockFilter = document.getElementById("stockFilter");
        const maxPriceFilter = document.getElementById("maxPriceFilter");
        const selectedBrand = brandFilter?.value || "all";
        const selectedStock = stockFilter?.value || "all";
        const maxPrice = Number(maxPriceFilter?.value || 0);
        const matchesBrand = selectedBrand === "all" || (product.Brand || "").toLowerCase() === selectedBrand;
        const matchesStock = selectedStock === "all" ||
            (selectedStock === "in" && Number(product.StockQuantity) > 3) ||
            (selectedStock === "low" && Number(product.StockQuantity) >= 1 && Number(product.StockQuantity) <= 3) ||
            (selectedStock === "out" && Number(product.StockQuantity) === 0);
        const matchesMaxPrice = !maxPrice || Number(product.Price || 0) <= maxPrice;
        const modeMatches =
            pageMode === "deals" ? Number(product.Discount || 0) > 0 :
            pageMode === "rated" ? product.Rating !== null && product.Rating !== undefined && Number(product.ReviewCount || 0) > 0 :
            pageMode === "smartphones" ? (product.Category || "").toLowerCase().includes("smartphone") :
            pageMode === "wishlist" ? wishlistIds.includes(Number(product.ProductID)) :
            pageMode === "compare" ? true : true;

        return matchesSearch && matchesCategory && matchesBrand && matchesStock && matchesMaxPrice && modeMatches;
    });

    // Sorting
    const sortValue = sortSelect?.value || "default";

    if (sortValue === "low") {
        filteredProducts.sort(
            (a, b) => (a.Price ?? Infinity) - (b.Price ?? Infinity)
        );
    }

    else if (sortValue === "high") {
        filteredProducts.sort(
            (a, b) => (b.Price ?? -Infinity) - (a.Price ?? -Infinity)
        );
    }

    else if (sortValue === "rating") {
        // Bayesian rating balances the star score with the number of Amazon ratings.
        // This prevents a 5.0 score from one review automatically beating a 4.8
        // score supported by hundreds of customers.
        const rated = allProducts.filter(p => p.Rating !== null && p.Rating !== undefined && Number(p.ReviewCount || 0) > 0);
        const globalAverage = rated.length
            ? rated.reduce((sum, p) => sum + Number(p.Rating), 0) / rated.length
            : 0;
        const minimumReviews = 20;
        const score = product => {
            if (product.Rating === null || product.Rating === undefined) return -1;
            const rating = Number(product.Rating);
            const count = Math.max(0, Number(product.ReviewCount || 0));
            return ((count / (count + minimumReviews)) * rating) +
                   ((minimumReviews / (count + minimumReviews)) * globalAverage);
        };
        filteredProducts.sort((a, b) =>
            score(b) - score(a) ||
            Number(b.ReviewCount || 0) - Number(a.ReviewCount || 0) ||
            Number(b.Rating || 0) - Number(a.Rating || 0)
        );
    }

    if (resetPage) currentPage = 1;
    displayProducts(filteredProducts);
    updateCatalogUrlState();
}


function updateCatalogUrlState() {
    if (isHomePage) return;
    const params = new URLSearchParams(window.location.search);
    params.set("page", String(currentPage));
    if (selectedCategory && selectedCategory !== "All") params.set("category", selectedCategory); else params.delete("category");
    if (sortSelect?.value && sortSelect.value !== "default") params.set("sort", sortSelect.value); else params.delete("sort");
    if (searchInput?.value.trim()) params.set("q", searchInput.value.trim()); else params.delete("q");
    history.replaceState({}, "", `${window.location.pathname}?${params.toString()}`);
}

// =========================
// Load Products from Flask API
// =========================

async function loadProducts() {

    if (productsGrid) productsGrid.textContent = "Loading products...";

    try {

        const response = await fetch("/api/products");

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        const data = await response.json();

        if (!Array.isArray(data)) {
            throw new Error(
                data.error || "Invalid products response"
            );
        }

        allProducts = data;
        buildCategoryButtons();
        if (productsGrid) {
            const params = new URLSearchParams(window.location.search);
            const initialSearch = params.get("q");
            const initialCategory = params.get("category");
            const initialSort = params.get("sort");
            const initialPage = Math.max(1, Number(params.get("page") || 1));
            if (initialSearch && searchInput) searchInput.value = initialSearch;
            if (initialSort && sortSelect) sortSelect.value = initialSort;
            if (initialCategory) selectedCategory = initialCategory;
            currentPage = initialPage;
            applyFilters(false);
            if (initialCategory) categoryFilter?.querySelectorAll(".category-btn").forEach(btn => btn.classList.toggle("active", btn.dataset.category === initialCategory));
        }

    } catch (error) {

        console.error("Error loading products:", error);

        if (productsGrid) productsGrid.textContent = "Something went wrong while loading products. Please try again.";
    }
}


// =========================
// Event Listeners
// =========================

// Search Button
function submitProductSearch() {
    const query = searchInput?.value.trim() || "";
    window.location.href = `/products?q=${encodeURIComponent(query)}`;
}
if (searchBtn) searchBtn.addEventListener("click", submitProductSearch);

if (searchInput) searchInput.addEventListener("keydown", event => {
    if (event.key === "Enter") {
        event.preventDefault();
        submitProductSearch();
    }
});

if (sortSelect) sortSelect.addEventListener("change", applyFilters);


// Build category filters from the actual imported catalog.
function buildCategoryButtons() {
    if (!categoryFilter) return;
    const categoryOrder = ["Smartphones", "Tablets", "Laptops", "Wearables", "Monitors", "TVs", "Desktops", "Styli"];
    const available = new Set(allProducts.map(p => p.Category).filter(Boolean));
    const categories = [
        ...categoryOrder.filter(category => available.has(category)),
        ...[...available].filter(category => !categoryOrder.includes(category)).sort((a, b) => a.localeCompare(b))
    ];
    categoryFilter.replaceChildren();
    const allButton = createElement("button", "category-btn active", uiTranslate("All"));
    allButton.dataset.category = "All";
    categoryFilter.appendChild(allButton);
    categories.forEach(category => {
        const button = createElement("button", "category-btn", uiTranslate(category));
        button.dataset.category = category;
        categoryFilter.appendChild(button);
    });
}

if (categoryFilter) {
    categoryFilter.addEventListener("click", event => {
        const button = event.target.closest(".category-btn");
        if (!button) return;
        categoryFilter.querySelectorAll(".category-btn").forEach(btn => btn.classList.remove("active"));
        button.classList.add("active");
        selectedCategory = button.dataset.category;
        applyFilters();
    });
}


if (prevPageButton) prevPageButton.addEventListener("click", () => {
    if (currentPage > 1) { currentPage--; displayProducts(currentFilteredProducts); updateCatalogUrlState(); window.scrollTo({top: 0, behavior: "smooth"}); }
});
if (nextPageButton) nextPageButton.addEventListener("click", () => {
    const totalPages = Math.ceil(currentFilteredProducts.length / pageSize);
    if (currentPage < totalPages) { currentPage++; displayProducts(currentFilteredProducts); updateCatalogUrlState(); window.scrollTo({top: 0, behavior: "smooth"}); }
});


// Lightweight English / Arabic interface toggle. Product names remain in their original catalog language.
const translations = {
  wishlist:"قائمة الأمنيات", compare:"مقارنة", cart:"السلة", login:"تسجيل الدخول", logout:"تسجيل الخروج", trackOrderTicker:"📦 تتبع طلبك", searchButton:"بحث", searchPlaceholder:"ابحث عن المنتجات...", footerTagline:"وجهتك لأحدث الأجهزة الإلكترونية.", footerHelp:"هل لديك سؤال أو تحتاج مساعدة بخصوص طلبك؟", footerThanks:"شكراً لاختيارك TechWorld", footerCopyright:"© 2026 TechWorld. جميع الحقوق محفوظة.",
  tickerDeals:"⚡ عروض خاصة", tickerPhones:"📱 أحدث الهواتف", tickerSupport:"💬 دعم واتساب", tickerNew:"✨ وصل حديثاً",
  welcome:"أهلاً بك في تك وورلد", heroTitle:"اكتشف أحدث التكنولوجيا", heroText:"اكتشف الهواتف واللابتوبات والإكسسوارات بأسعار مميزة.",
  explore:"تصفح المنتجات", chatWhatsapp:"تواصل معنا عبر واتساب", discover:"اكتشف تك وورلد", findYourNext:"اعثر على منتجك القادم",
  hotDeals:"عروض مميزة", hotDealsText:"عروض لفترة محدودة تستحق المشاهدة", exploreDeals:"اكتشف العروض ←", topRated:"الأعلى تقييماً",
  topRatedText:"منتجات مفضلة وتقييمات مرتفعة", viewTopRated:"شاهد الأعلى تقييماً ←", smartphones:"أحدث الهواتف",
  smartphonesText:"اكتشف سامسونج وشاومي والمزيد", shopPhones:"تسوق الهواتف ←", wishlistText:"احتفظ بمنتجاتك المفضلة في مكان واحد", viewWishlist:"عرض قائمة الأمنيات ←", compareProducts:"قارن المنتجات",
  compareText:"قارن الأجهزة التي اخترتها", startCompare:"ابدأ المقارنة ←", pickedForYou:"اختياراتنا لك", featuredProducts:"منتجات مميزة",
  viewAllProducts:"تصفح كل المنتجات", contactUs:"تواصل معنا", needHelp:"هل لديك سؤال أو تحتاج مساعدة؟", whatsapp:"واتساب",
  defaultSorting:"الترتيب الافتراضي", priceLow:"السعر: من الأقل للأعلى", priceHigh:"السعر: من الأعلى للأقل"
};
function setLanguage(lang) {
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  document.body.classList.toggle("arabic-ui", lang === "ar");
  document.querySelectorAll("[data-i18n]").forEach(el => {
    const key = el.dataset.i18n;
    if (!el.dataset.originalText) el.dataset.originalText = el.textContent;
    if (lang === "ar" && translations[key]) el.textContent = translations[key];
    else if (lang === "en") el.textContent = el.dataset.originalText;
  });
  const search = document.getElementById("searchInput");
  if (search) search.placeholder = lang === "ar" ? "ابحث عن المنتجات..." : "Search for products...";
  const welcomeUser = document.querySelector(".welcome-user");
  if (welcomeUser) { const name = welcomeUser.dataset.userName || welcomeUser.textContent.replace(/^Welcome,\s*/, "").replace(/!$/, ""); welcomeUser.dataset.userName = name; welcomeUser.textContent = lang === "ar" ? `أهلاً ${name}!` : `Welcome, ${name}!`; }
  document.querySelectorAll(".first-order-offer-track span").forEach(el => { if (!el.dataset.originalText) el.dataset.originalText = el.textContent; el.innerHTML = lang === "ar" ? "🎉 أهلاً بك في TechWorld — استخدم <strong>NEW10</strong> للحصول على خصم 10% على أول طلب" : "🎉 Welcome to TechWorld — use <strong>NEW10</strong> for 10% OFF your first order"; });
  const btn = document.getElementById("languageToggle");
  if (btn) btn.textContent = lang === "ar" ? "EN" : "AR";
  const catalogTitle = document.getElementById("catalogTitle");
  if (catalogTitle) {
    const pageTitles = { products:["Our Products","كل المنتجات"], deals:["Special Deals","العروض الخاصة"], rated:["Top Rated","الأعلى تقييماً"], smartphones:["Latest Smartphones","أحدث الهواتف"], wishlist:["My Wishlist","قائمة أمنياتي"], compare:["Compare Products","مقارنة المنتجات"] };
    const pair = pageTitles[pageMode];
    if (pair) catalogTitle.textContent = pair[lang === "ar" ? 1 : 0];
  }
  localStorage.setItem("techworld_language", lang);
  window.dispatchEvent(new Event("techworld-language-changed"));
  if (allProducts.length && productsGrid) { buildCategoryButtons(); displayProducts(currentFilteredProducts); }
}
document.querySelectorAll("[data-i18n]").forEach(el => { el.dataset.originalText = el.textContent; });
const languageToggle = document.getElementById("languageToggle");
if (languageToggle) languageToggle.addEventListener("click", () => setLanguage((localStorage.getItem("techworld_language") || "en") === "en" ? "ar" : "en"));
setLanguage(localStorage.getItem("techworld_language") || "en");

// =========================
// Start Application
// =========================

if (productsGrid) loadProducts();
updateSavedCounts();
syncSavedProducts();



// Catalog refinement controls
(function initCatalogFilters(){
  const brand = document.getElementById("brandFilter");
  const stock = document.getElementById("stockFilter");
  const maxPrice = document.getElementById("maxPriceFilter");
  const clear = document.getElementById("clearFilters");
  const refresh = () => { if (typeof applyFilters === "function") applyFilters(true); };
  [brand,stock,maxPrice].forEach(el => { if(el) el.addEventListener(el.tagName === "INPUT" ? "input" : "change", refresh); });
  if(clear) clear.addEventListener("click", () => { if(brand) brand.value="all"; if(stock) stock.value="all"; if(maxPrice) maxPrice.value=""; refresh(); });

})();
