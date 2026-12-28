/* =========================================================
   RYAN STORE MANAGEMENT SYSTEM
   Main JavaScript File (Vanilla JS + jQuery)
   Data is loaded from the FastAPI/MySQL REST API.
   ========================================================= */

const DB = {
  USERS: "ryan_users",
  PRODUCTS: "ryan_products",
  CUSTOMERS: "ryan_customers",
  SALES: "ryan_sales",
  SESSION: "ryan_session",
  CATEGORIES: "ryan_categories"
};

const API_BASE_URL = (window.RYAN_API_BASE_URL || "http://127.0.0.1:8001/api/v1").replace(/\/$/, "");
let store = { users: [], products: [], customers: [], sales: [], categories: [], stockBatches: [], topSeller: null, session: null };
let accessToken = sessionStorage.getItem("ryan_access_token");
let pendingSaleKey = null;
let saleSubmitting = false;

function getData(key) {
  const collections = {
    [DB.USERS]: "users",
    [DB.PRODUCTS]: "products",
    [DB.CUSTOMERS]: "customers",
    [DB.SALES]: "sales",
    [DB.CATEGORIES]: "categories"
  };
  return store[collections[key]] || [];
}
function apiRoute(action, payload) {
  const id = encodeURIComponent(String(payload?.id || ""));
  const routes = {
    login: ["POST", "/auth/login"],
    register: ["POST", "/auth/register"],
    "profile-save": ["PUT", "/auth/me"],
    "password-reset-request": ["POST", "/auth/password-reset-requests"],
    "product-save": [payload?.id ? "PUT" : "POST", payload?.id ? `/products/${id}` : "/products"],
    "product-delete": ["DELETE", `/products/${id}`],
    "batch-receive": ["POST", "/inventory/batches"],
    "customer-save": [payload?.id ? "PUT" : "POST", payload?.id ? `/customers/${id}` : "/customers"],
    "customer-delete": ["DELETE", `/customers/${id}`],
    "user-save": [payload?.id ? "PUT" : "POST", payload?.id ? `/admin/users/${id}` : "/admin/users"],
    "user-delete": ["DELETE", `/admin/users/${id}`],
    "password-reset-resolve": ["POST", `/admin/password-reset-requests/${encodeURIComponent(String(payload?.requestId || ""))}/resolve`],
    "sale-create": ["POST", "/sales"],
    "sale-void": ["POST", `/sales/${encodeURIComponent(String(payload?.saleId || ""))}/void`]
  };
  return routes[action] || null;
}

async function requestApi(action, payload) {
  if (action === "logout") {
    accessToken = null;
    sessionStorage.removeItem("ryan_access_token");
    store.session = null;
    return { ok: true };
  }
  const route = apiRoute(action, payload || {});
  if (!route) throw new Error("This operation is not available.");
  const headers = { "Content-Type": "application/json" };
  if (accessToken) headers.Authorization = "Bearer " + accessToken;
  let response;
  try {
    response = await fetch(API_BASE_URL + route[1], {
      method: route[0],
      cache: "no-store",
      headers,
      body: route[0] === "GET" || route[0] === "DELETE" ? undefined : JSON.stringify(payload || {})
    });
  } catch (_) {
    throw new Error("Cannot connect to the store API. Check that the FastAPI service is running.");
  }
  let result = {};
  try {
    result = await response.json();
  } catch (_) {
    result = { error: "The store API returned an invalid response." };
  }
  if (!response.ok) {
    const error = new Error(result.error || "The request could not be completed.");
    error.status = response.status;
    throw error;
  }
  if (result.access_token) {
    accessToken = result.access_token;
    sessionStorage.setItem("ryan_access_token", accessToken);
  }
  return result;
}
async function loadStore() {
  const headers = {};
  if (accessToken) headers.Authorization = "Bearer " + accessToken;
  let response;
  try {
    response = await fetch(API_BASE_URL + "/bootstrap", { headers, cache: "no-store" });
  } catch (_) {
    throw new Error("Cannot connect to the store API. Check that the FastAPI service is running.");
  }
  let result = {};
  try {
    result = await response.json();
  } catch (_) {
    result = { error: "The store API returned an invalid response." };
  }
  if (!response.ok) {
    const error = new Error(result.error || "Unable to load store data.");
    error.status = response.status;
    throw error;
  }
  store = {
    users: (result.users || []).map(user => ({ ...user, id: Number(user.id) })),
    products: (result.products || []).map(product => ({
      ...product,
      id: Number(product.id),
      price: Number(product.price),
      stock: Number(product.stock)
    })),
    customers: (result.customers || []).map(customer => ({
      ...customer,
      id: Number(customer.id),
      totalPurchases: Number(customer.totalPurchases)
    })),
    sales: (result.sales || []).map(sale => ({
      ...sale,
      items: Number(sale.items),
      subtotal: Number(sale.subtotal || 0),
      discount: Number(sale.discount || 0),
      total: Number(sale.total),
      details: Array.isArray(sale.details) ? sale.details.map(item => ({
        ...item,
        quantity: Number(item.quantity),
        unitPrice: Number(item.unitPrice)
      })) : []
    })),
    stockBatches: (result.stockBatches || []).map(batch => ({
      ...batch,
      id: Number(batch.id),
      productId: Number(batch.productId),
      receivedQuantity: Number(batch.receivedQuantity),
      remainingQuantity: Number(batch.remainingQuantity)
    })),
    topSeller: result.topSeller
      ? { ...result.topSeller, quantitySold: Number(result.topSeller.quantitySold) }
      : null,
    categories: result.categories || [],
    resetRequests: result.resetRequests || [],
    auditLogs: result.auditLogs || [],
    session: result.user
  };
}
function escapeHtml(value) {
  return String(value == null ? "" : value).replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[char]));
}
function formatPeso(num) { return "₱" + Number(num).toLocaleString("en-PH", { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
function formatDate(d) { return new Date(d).toLocaleDateString("en-PH", { year: "numeric", month: "short", day: "numeric" }); }
function todayInputDate() {
  const date = new Date();
  return [date.getFullYear(), String(date.getMonth() + 1).padStart(2, "0"), String(date.getDate()).padStart(2, "0")].join("-");
}

function getStockStatus(stock) {
  if (stock <= 0) return "Out of Stock";
  if (stock <= 10) return "Low Stock";
  return "Available";
}
function statusBadgeClass(status) {
  if (status === "Available") return "badge-success";
  if (status === "Low Stock") return "badge-warning";
  if (status === "Out of Stock") return "badge-danger";
  if (status === "Active") return "badge-success";
  if (status === "Inactive") return "badge-secondary";
  return "badge-secondary";
}

/* ---------------------------------------------------------
   2. TOAST NOTIFICATIONS
   --------------------------------------------------------- */
function showToast(message, type = "success") {
  const icons = { success: "bi-check-circle", danger: "bi-x-circle", warning: "bi-exclamation-triangle", info: "bi-info-circle" };
  const id = "toast-" + Date.now();
  const toastHtml = `
    <div id="${id}" class="toast align-items-center toast-${type} border-0" role="alert" data-bs-delay="3500">
      <div class="d-flex">
        <div class="toast-body"><i class="bi ${icons[type]} me-2"></i>${escapeHtml(message)}</div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
      </div>
    </div>`;
  if ($("#toastContainer").length === 0) {
    $("body").append('<div id="toastContainer" class="toast-container position-fixed bottom-0 end-0 p-3" style="z-index:1080;"></div>');
  }
  $("#toastContainer").append(toastHtml);
  const toastEl = document.getElementById(id);
  const toast = new bootstrap.Toast(toastEl);
  toast.show();
  toastEl.addEventListener("hidden.bs.toast", () => toastEl.remove());
}

/* ---------------------------------------------------------
   3. AUTH / SESSION
   --------------------------------------------------------- */
function getSession() { return store.session; }

function requireAuth() {
  if (document.body.contains(document.getElementById("sidebar")) && !getSession()) {
    window.location.href = "index.php";
  }
}

function applySessionToUI() {
  const session = getSession();
  if (!session) return;
  $("#currentUserName").text(session.fullName || session.username);
  $("#currentUserRole").text(session.role);
  $(".avatar").text((session.fullName || session.username).charAt(0).toUpperCase());

  addProfileEditor(session);

  // Hide Users nav link for non-admins
  if (session.role !== "Admin") {
    $('.nav-link[data-page="users"]').addClass("d-none");
    $(".admin-only").addClass("d-none");
  }
  if (session.role === "Staff") {
    $('.nav-link[data-page="sales"], .nav-link[data-page="customers"], .nav-link[data-page="reports"]').addClass("d-none");
  }
}

function addProfileEditor(session) {
  if (document.getElementById("profileModal")) return;
  $("body").append(`
    <div class="modal fade" id="profileModal" tabindex="-1"><div class="modal-dialog"><form class="modal-content" id="profileForm">
      <div class="modal-header"><h5 class="modal-title">My profile</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div>
      <div class="modal-body">
        <label class="form-label" for="profileName">Full name</label>
        <input class="form-control mb-3" id="profileName" maxlength="150" required>
        <label class="form-label" for="profileCurrent">Current password (only to change password)</label>
        <input class="form-control mb-3" id="profileCurrent" type="password" autocomplete="current-password">
        <label class="form-label" for="profileNew">New password (at least 12 characters)</label>
        <input class="form-control" id="profileNew" type="password" minlength="12" autocomplete="new-password">
      </div>
      <div class="modal-footer"><button type="submit" class="btn btn-primary-custom">Save</button></div>
    </form></div></div>`);
  $("#currentUserName").css("cursor", "pointer").attr("title", "Edit my profile").on("click", function () {
    $("#profileName").val(store.session.fullName);
    $("#profileCurrent, #profileNew").val("");
    bootstrap.Modal.getOrCreateInstance(document.getElementById("profileModal")).show();
  });
  $("#profileForm").on("submit", async function (event) {
    event.preventDefault();
    try {
      const result = await requestApi("profile-save", {
        fullName: $("#profileName").val(),
        currentPassword: $("#profileCurrent").val(),
        newPassword: $("#profileNew").val()
      });
      store.session = result.user;
      applySessionToUI();
      bootstrap.Modal.getInstance(document.getElementById("profileModal")).hide();
      showToast("Profile updated.", "success");
    } catch (error) {
      showToast(error.message, "danger");
    }
  });
}

/* Client-side validation: trim required fields and block invalid submissions. */
document.addEventListener("submit", function (event) {
  const form = event.target;
  if (form.id === "loginForm") return;
  form.querySelectorAll("input[required]:not([type=password]):not([type=file]), textarea[required]")
    .forEach(field => { field.value = field.value.trim(); });
  if (!form.checkValidity()) {
    event.preventDefault();
    event.stopImmediatePropagation();
    form.reportValidity();
  }
}, true);

function setActiveNavLink() {
  const path = window.location.pathname.split("/").pop() || "dashboard.php";
  $(".sidebar .nav-link").each(function () {
    const href = $(this).attr("href");
    if (href === path) $(this).addClass("active"); else $(this).removeClass("active");
  });
}

function handleLogin() {
  $("#loginForm").on("submit", async function (e) {
    e.preventDefault();
    const username = $("#loginUsername").val().trim();
    const password = $("#loginPassword").val();
    const $alert = $("#loginAlert");
    const $btn = $("#btnLogin");

    $alert.addClass("d-none");

    if (!username || !password) {
      $alert.removeClass("d-none alert-success").addClass("alert-danger").text("Please enter both username and password.");
      return;
    }

    $btn.find(".btn-text").addClass("d-none");
    $btn.find(".spinner-border").removeClass("d-none");
    $btn.prop("disabled", true);

    try {
      const result = await requestApi("login", { username, password });
      store.session = result.user;
      $alert.removeClass("d-none alert-danger").addClass("alert-success").text("Login successful! Redirecting to dashboard...");
      setTimeout(() => { window.location.href = "dashboard.php"; }, 500);
    } catch (error) {
      $alert.removeClass("d-none alert-success").addClass("alert-danger").text(error.message);
      $btn.find(".btn-text").removeClass("d-none");
      $btn.find(".spinner-border").addClass("d-none");
      $btn.prop("disabled", false);
    }
  });

  $("#registerForm").on("submit", async function (event) {
    event.preventDefault();
    const $alert = $("#registerAlert");
    $alert.addClass("d-none");
    try {
      const result = await requestApi("register", {
        fullName: $("#registerFullName").val().trim(),
        username: $("#registerUsername").val().trim(),
        password: $("#registerPassword").val()
      });
      store.session = result.user;
      bootstrap.Modal.getOrCreateInstance(document.getElementById("registerModal")).hide();
      window.location.href = "dashboard.php";
    } catch (error) {
      $alert.removeClass("d-none alert-success").addClass("alert-danger").text(error.message);
    }
  });

  $("#togglePassword").on("click", function () {
    const input = $("#loginPassword");
    const icon = $(this).find("i");
    if (input.attr("type") === "password") { input.attr("type", "text"); icon.removeClass("bi-eye").addClass("bi-eye-slash"); }
    else { input.attr("type", "password"); icon.removeClass("bi-eye-slash").addClass("bi-eye"); }
  });

}

function handleLogout() {
  $("#logoutBtn, #logoutBtn2").on("click", async function (e) {
    e.preventDefault();
    if (confirm("Are you sure you want to logout?")) {
      try {
        await requestApi("logout");
        window.location.href = "index.php";
      } catch (error) {
        showToast(error.message, "danger");
      }
    }
  });
}

/* ---------------------------------------------------------
   4. SIDEBAR / RESPONSIVE NAV
   --------------------------------------------------------- */
function initSidebar() {
  $("#toggleSidebar").on("click", function () {
    $("#sidebar").toggleClass("show");
    $("#sidebarOverlay").toggleClass("show");
  });
  $("#sidebarOverlay").on("click", function () {
    $("#sidebar").removeClass("show");
    $(this).removeClass("show");
  });
  $(".topbar-search input").on("keydown", function (event) {
    if (event.key !== "Enter") return;
    const term = $(this).val().trim();
    if (!term) return;
    window.location.href = "products.php?q=" + encodeURIComponent(term);
  });
}

/* ---------------------------------------------------------
   5. DASHBOARD PAGE
   --------------------------------------------------------- */
function initDashboard() {
  if (!$("#dashboardPage").length) return;

  const products = getData(DB.PRODUCTS);
  const customers = getData(DB.CUSTOMERS);
  const sales = getData(DB.SALES);

  $("#todayDate").text(new Date().toLocaleDateString("en-PH", { weekday: "long", year: "numeric", month: "long", day: "numeric" }));
  $("#statTotalProducts").text(products.length);
  $("#statProductCategories").text(new Set(store.categories).size);
  const topSeller = store.topSeller;
  $("#topSellerName").text(topSeller?.name || "No sales yet");
  $("#topSellerQuantity").text(topSeller
    ? `${topSeller.quantitySold.toLocaleString()} units sold`
    : "Completed sales will appear here");

  const todayStr = new Date().toDateString();
  const todaySales = sales.filter(s => s.status !== "Voided" && new Date(s.date).toDateString() === todayStr);
  const todayTotal = todaySales.reduce((sum, s) => sum + s.total, 0);
  $("#statTodaySales").text(formatPeso(todayTotal));
  $("#statCustomers").text(customers.length);

  // Low stock alerts
  const lowStockProducts = products.filter(p => p.stock <= 10).sort((a, b) => a.stock - b.stock);
  const $lowStockList = $("#lowStockList").empty();
  if (lowStockProducts.length === 0) {
    $lowStockList.append('<li class="list-group-item text-muted small">No low-stock items. Great job!</li>');
  } else {
    lowStockProducts.slice(0, 6).forEach(p => {
      const status = getStockStatus(p.stock);
      $lowStockList.append(`
        <li class="list-group-item d-flex justify-content-between align-items-center">
          <a class="d-flex justify-content-between align-items-center flex-grow-1 text-reset" href="products.php?productId=${p.id}">
            <div><div class="fw-semibold small">${escapeHtml(p.name)}</div><div class="text-muted small">${escapeHtml(p.category)}</div></div>
            <span class="badge-status ${statusBadgeClass(status)}">${p.stock} left</span>
          </a>
        </li>`);
    });
  }

  // Recent transactions
  const recent = [...sales].sort((a, b) => new Date(b.date) - new Date(a.date)).slice(0, 6);
  const $tbody = $("#recentTransactionsTable tbody").empty();
  recent.forEach(s => {
    $tbody.append(`<tr>
      <td><a class="dashboard-sale-link" href="sales.php?saleId=${encodeURIComponent(s.id)}"><strong>${escapeHtml(s.id)}</strong></a></td>
      <td>${escapeHtml(s.customer)}</td>
      <td>${s.items}</td>
      <td>${formatPeso(s.total)}</td>
      <td>${formatDate(s.date)}</td>
    </tr>`);
  });

  renderSalesChart(sales);
}

function renderSalesChart(sales) {
  const canvas = document.getElementById("salesChart");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const days = [];
  const totals = [];
  for (let i = 6; i >= 0; i--) {
    const d = new Date();
    d.setDate(d.getDate() - i);
    const label = d.toLocaleDateString("en-PH", { weekday: "short" });
    const total = sales.filter(s => s.status !== "Voided" && new Date(s.date).toDateString() === d.toDateString()).reduce((sum, s) => sum + s.total, 0);
    days.push(label);
    totals.push(total);
  }
  drawBarChart(ctx, canvas, days, totals, "#1976D2");
}

/* Lightweight custom canvas bar chart (no external chart library) */
function drawBarChart(ctx, canvas, labels, values, color) {
  const dpr = window.devicePixelRatio || 1;
  const cssWidth = canvas.parentElement.clientWidth - 40;
  const cssHeight = 260;
  canvas.width = cssWidth * dpr;
  canvas.height = cssHeight * dpr;
  canvas.style.width = cssWidth + "px";
  canvas.style.height = cssHeight + "px";
  ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, cssWidth, cssHeight);

  const max = Math.max(...values, 100) * 1.2;
  const padding = 35;
  const chartWidth = cssWidth - padding * 2;
  const chartHeight = cssHeight - padding * 2;
  const barWidth = chartWidth / values.length * 0.5;
  const gap = chartWidth / values.length;

  // grid lines
  ctx.strokeStyle = "#E7EBF1";
  ctx.lineWidth = 1;
  ctx.font = "11px Inter, sans-serif";
  ctx.fillStyle = "#6C7A89";
  for (let i = 0; i <= 4; i++) {
    const y = padding + (chartHeight / 4) * i;
    ctx.beginPath();
    ctx.moveTo(padding, y);
    ctx.lineTo(cssWidth - padding, y);
    ctx.stroke();
    const val = Math.round(max - (max / 4) * i);
    ctx.fillText("₱" + val, 2, y + 4);
  }

  // bars
  values.forEach((v, i) => {
    const barHeight = (v / max) * chartHeight;
    const x = padding + gap * i + (gap - barWidth) / 2;
    const y = padding + chartHeight - barHeight;
    const grad = ctx.createLinearGradient(0, y, 0, padding + chartHeight);
    grad.addColorStop(0, "#1976D2");
    grad.addColorStop(1, "#0D47A1");
    ctx.fillStyle = grad;
    roundRect(ctx, x, y, barWidth, barHeight, 6);
    ctx.fill();
    ctx.fillStyle = "#1E2430";
    ctx.textAlign = "center";
    ctx.fillText(labels[i], x + barWidth / 2, padding + chartHeight + 18);
  });
  ctx.textAlign = "left";
}
function roundRect(ctx, x, y, w, h, r) {
  if (h < r) r = h;
  ctx.beginPath();
  ctx.moveTo(x, y + r);
  ctx.arcTo(x, y + h, x + r, y + h, r);
  ctx.arcTo(x + w, y + h, x + w, y + h - r, r);
  ctx.arcTo(x + w, y, x + w - r, y, r);
  ctx.arcTo(x, y, x, y + r, r);
  ctx.closePath();
}

/* ---------------------------------------------------------
   6. PRODUCTS PAGE
   --------------------------------------------------------- */
function populateCategoryDropdowns() {
  const cats = getData(DB.CATEGORIES);
  const $filter = $("#categoryFilter");
  const $form = $("#productCategory");
  if ($filter.length) { cats.forEach(c => $filter.append(`<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`)); }
  if ($form.length) { cats.forEach(c => $form.append(`<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`)); }
}

function renderProductsTable() {
  const $tbody = $("#productsTable tbody");
  if (!$tbody.length) return;
  const products = getData(DB.PRODUCTS);
  const search = ($("#productSearch").val() || "").toLowerCase();
  const category = $("#categoryFilter").val();
  const statusFilter = $("#statusFilterProduct").val();

  let filtered = products.filter(p => {
    const matchSearch = p.name.toLowerCase().includes(search);
    const matchCategory = !category || p.category === category;
    const status = getStockStatus(p.stock);
    const matchStatus = !statusFilter || status === statusFilter;
    return matchSearch && matchCategory && matchStatus;
  });

  $tbody.empty();
  $("#productCount").text(filtered.length + " items");
  $("#productsEmptyState").toggleClass("d-none", filtered.length > 0);

  filtered.forEach((p, idx) => {
    const status = getStockStatus(p.stock);
    const actions = getSession()?.role === "Admin"
      ? `<button class="btn-icon-action btn-edit-product" data-id="${p.id}" title="Edit"><i class="bi bi-pencil text-primary"></i></button>
          <button class="btn-icon-action btn-delete-product" data-id="${p.id}" title="Deactivate"><i class="bi bi-trash text-danger"></i></button>`
      : '<span class="text-muted">View only</span>';
    $tbody.append(`
      <tr id="product-row-${p.id}">
        <td>${idx + 1}</td>
        <td><strong>${escapeHtml(p.name)}</strong></td>
        <td>${escapeHtml(p.category)}</td>
        <td>${formatPeso(p.price)}</td>
        <td>${p.stock}</td>
        <td><span class="badge-status ${statusBadgeClass(status)}">${status}</span></td>
        <td class="text-end">${actions}</td>
      </tr>`);
  });
}

function initProductsPage() {
  if (!$("#productsPage").length) return;
  populateCategoryDropdowns();
  if (getSession()?.role !== "Admin") $("#btnAddProduct").addClass("d-none");
  const searchParams = new URLSearchParams(window.location.search);
  const productId = Number(searchParams.get("productId"));
  const linkedProduct = getData(DB.PRODUCTS).find(product => product.id === productId);
  const searchParam = searchParams.get("q");
  if (linkedProduct) $("#productSearch").val(linkedProduct.name);
  else if (searchParam) $("#productSearch").val(searchParam);
  renderProductsTable();
  if (linkedProduct) {
    const row = document.getElementById("product-row-" + linkedProduct.id);
    if (row) {
      row.classList.add("table-warning");
      row.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }

  $("#productSearch, #categoryFilter, #statusFilterProduct").on("input change", renderProductsTable);
  $("#productStock").on("input", function () {
    const hasInitialStock = Number($(this).val()) > 0;
    $("#productBatchCode, #productReceivedOn").prop("required", hasInitialStock);
  });

  $("#btnAddProduct").on("click", function () {
    $("#productForm")[0].reset();
    $("#productId").val("");
    $("#productStock").prop("disabled", false);
    $("#initialStockField, #initialBatchFields").removeClass("d-none");
    $("#productStockHelp").removeClass("d-none");
    $("#editStockHelp").addClass("d-none");
    $("#productBatchCode").val("");
    $("#productReceivedOn").val(todayInputDate());
    $("#productBatchCode, #productReceivedOn").prop("required", false);
    $("#productModalLabel").text("Add Product");
  });

  $(document).on("click", ".btn-edit-product", function () {
    const id = Number($(this).data("id"));
    const products = getData(DB.PRODUCTS);
    const p = products.find(x => x.id === id);
    if (!p) return;
    $("#productModalLabel").text("Edit Product");
    $("#productId").val(p.id);
    $("#productName").val(p.name);
    $("#productCategory").val(p.category);
    $("#productPrice").val(p.price);
    $("#productStock").val(p.stock).prop("disabled", true);
    $("#productBatchCode, #productReceivedOn").prop("required", false);
    $("#initialStockField, #initialBatchFields, #productStockHelp").addClass("d-none");
    $("#editStockHelp").removeClass("d-none");
    $("#productCurrentStock").text(p.stock);
    new bootstrap.Modal(document.getElementById("productModal")).show();
  });

  $("#productForm").on("submit", async function (e) {
    e.preventDefault();
    const $btn = $("#btnSaveProduct");
    $btn.find(".btn-text").addClass("d-none");
    $btn.find(".spinner-border").removeClass("d-none");
    $btn.prop("disabled", true);

    try {
      const id = $("#productId").val();
      await requestApi("product-save", {
        id: id || 0,
        name: $("#productName").val().trim(),
        category: $("#productCategory").val(),
        price: $("#productPrice").val(),
        stock: $("#productStock").val(),
        batchCode: $("#productBatchCode").val().trim(),
        receivedOn: $("#productReceivedOn").val()
      });
      await loadStore();
      bootstrap.Modal.getInstance(document.getElementById("productModal")).hide();
      renderProductsTable();
      renderInventoryTable();
      renderPOSProducts();
      showToast(id ? "Product updated successfully!" : "Product added successfully!", "success");
    } catch (error) {
      showToast(error.message, "danger");
    } finally {
      $btn.find(".btn-text").removeClass("d-none");
      $btn.find(".spinner-border").addClass("d-none");
      $btn.prop("disabled", false);
    }
  });

  let deleteId = null;
  $(document).on("click", ".btn-delete-product", function () {
    deleteId = Number($(this).data("id"));
    const p = getData(DB.PRODUCTS).find(x => x.id === deleteId);
    $("#deleteProductName").text(p ? p.name : "");
    new bootstrap.Modal(document.getElementById("deleteProductModal")).show();
  });
  $("#btnConfirmDeleteProduct").on("click", async function () {
    try {
      await requestApi("product-delete", { id: deleteId });
      await loadStore();
      bootstrap.Modal.getInstance(document.getElementById("deleteProductModal")).hide();
      renderProductsTable();
      renderInventoryTable();
      renderPOSProducts();
      showToast("Product deleted successfully!", "success");
    } catch (error) {
      showToast(error.message, "danger");
    }
  });
}

/* ---------------------------------------------------------
   7. INVENTORY PAGE
   --------------------------------------------------------- */
function renderInventoryTable() {
  const $tbody = $("#inventoryTable tbody");
  if (!$tbody.length) return;
  const products = getData(DB.PRODUCTS);
  const search = ($("#inventorySearch").val() || "").toLowerCase();
  const statusFilter = $("#inventoryStatusFilter").val();
  const batchesByProduct = new Map();
  store.stockBatches.forEach(batch => {
    const batches = batchesByProduct.get(batch.productId) || [];
    batches.push(batch);
    batchesByProduct.set(batch.productId, batches);
  });

  let filtered = products.filter(p => {
    const status = getStockStatus(p.stock);
    return p.name.toLowerCase().includes(search) && (!statusFilter || status === statusFilter);
  });

  $tbody.empty();
  filtered.forEach((p, idx) => {
    const status = getStockStatus(p.stock);
    const batchActions = getSession()?.role === "Admin"
      ? `<button class="btn btn-sm btn-outline-secondary btn-view-batches" data-id="${p.id}">View (${(batchesByProduct.get(p.id) || []).length})</button>
         <button class="btn btn-sm btn-outline-primary btn-receive-batch" data-id="${p.id}">Receive</button>`
      : `<button class="btn btn-sm btn-outline-secondary btn-view-batches" data-id="${p.id}">View (${(batchesByProduct.get(p.id) || []).length})</button>`;
    $tbody.append(`
      <tr>
        <td>${idx + 1}</td>
        <td><strong>${escapeHtml(p.name)}</strong></td>
        <td>${escapeHtml(p.category)}</td>
        <td>${p.stock}</td>
        <td>${formatPeso(p.price)}</td>
        <td>${formatPeso(p.price * p.stock)}</td>
        <td><span class="badge-status ${statusBadgeClass(status)}">${status}</span></td>
        <td class="text-nowrap">${batchActions}</td>
      </tr>`);
  });

  $("#invTotalItems").text(products.reduce((s, p) => s + p.stock, 0).toLocaleString());
  $("#invAvailable").text(products.filter(p => getStockStatus(p.stock) === "Available").length);
  $("#invLowStock").text(products.filter(p => getStockStatus(p.stock) === "Low Stock").length);
  $("#invOutOfStock").text(products.filter(p => getStockStatus(p.stock) === "Out of Stock").length);
}

function initInventoryPage() {
  if (!$("#inventoryPage").length) return;
  renderInventoryTable();
  $("#inventorySearch, #inventoryStatusFilter").on("input change", renderInventoryTable);

  $(document).on("click", ".btn-view-batches", function () {
    const productId = Number($(this).data("id"));
    const product = getData(DB.PRODUCTS).find(item => item.id === productId);
    if (!product) return;
    $("#stockBatchesProductName").text(product.name);
    const batches = store.stockBatches.filter(batch => batch.productId === productId);
    const $tbody = $("#stockBatchesTableBody").empty();
    if (!batches.length) {
      $tbody.append('<tr><td colspan="4" class="text-center text-muted">No stock batches recorded.</td></tr>');
    } else {
      batches.forEach(batch => {
        $tbody.append(`<tr><td>${escapeHtml(batch.batchCode)}</td><td>${formatDate(batch.receivedAt)}</td><td>${batch.receivedQuantity}</td><td>${batch.remainingQuantity}</td></tr>`);
      });
    }
    bootstrap.Modal.getOrCreateInstance(document.getElementById("stockBatchesModal")).show();
  });

  $(document).on("click", ".btn-receive-batch", function () {
    const product = getData(DB.PRODUCTS).find(item => item.id === Number($(this).data("id")));
    if (!product) return;
    $("#receiveBatchForm")[0].reset();
    $("#receiveBatchProductId").val(product.id);
    $("#receiveBatchProductName").text(product.name);
    $("#receiveBatchDate").val(todayInputDate());
    bootstrap.Modal.getOrCreateInstance(document.getElementById("receiveBatchModal")).show();
  });

  $("#receiveBatchForm").on("submit", async function (event) {
    event.preventDefault();
    try {
      await requestApi("batch-receive", {
        productId: $("#receiveBatchProductId").val(),
        batchCode: $("#receiveBatchCode").val().trim(),
        quantity: $("#receiveBatchQuantity").val(),
        receivedOn: $("#receiveBatchDate").val()
      });
      await loadStore();
      bootstrap.Modal.getInstance(document.getElementById("receiveBatchModal")).hide();
      renderInventoryTable();
      renderProductsTable();
      renderPOSProducts();
      showToast("Stock batch received successfully.", "success");
    } catch (error) {
      showToast(error.message, "danger");
    }
  });
}

/* ---------------------------------------------------------
   8. SALES / POS PAGE
   --------------------------------------------------------- */
let cart = [];
let lastReceipt = null;

function renderPOSProducts() {
  const $grid = $("#posProductGrid");
  if (!$grid.length) return;
  const products = getData(DB.PRODUCTS);
  const search = ($("#posProductSearch").val() || "").toLowerCase();
  const filtered = products.filter(p => p.name.toLowerCase().includes(search));

  $grid.empty();
  if (filtered.length === 0) {
    $grid.append('<div class="empty-state"><i class="bi bi-search"></i><p>No products found</p></div>');
    return;
  }
  filtered.forEach(p => {
    const status = getStockStatus(p.stock);
    const disabled = p.stock <= 0 ? "disabled" : "";
    $grid.append(`
      <div class="pos-product-card text-center">
        <i class="bi bi-box-seam" style="font-size:1.6rem;color:#1976D2;"></i>
        <div class="pos-product-name mt-1">${escapeHtml(p.name)}</div>
        <div class="pos-product-price">${formatPeso(p.price)}</div>
        <div class="pos-product-stock badge-status ${statusBadgeClass(status)}">${status === "Out of Stock" ? "Out of Stock" : p.stock + " in stock"}</div>
        <button class="btn btn-sm btn-primary-custom w-100 mt-2 btn-add-to-cart" data-id="${p.id}" ${disabled}>
          <i class="bi bi-plus-lg"></i> Add
        </button>
      </div>`);
  });
}

function renderCustomerSelect() {
  const $select = $("#posCustomerSelect");
  if (!$select.length) return;
  const customers = getData(DB.CUSTOMERS);
  $select.find('option:not([value="walkin"])').remove();
  customers.forEach(c => $select.append(`<option value="${c.id}">${escapeHtml(c.name)}</option>`));
}

function renderCart() {
  const $tbody = $("#cartTableBody");
  if (!$tbody.length) return;
  $tbody.empty();

  if (cart.length === 0) {
    $("#cartEmptyState").removeClass("d-none");
    $("#cartTable").addClass("d-none");
  } else {
    $("#cartEmptyState").addClass("d-none");
    $("#cartTable").removeClass("d-none");
    cart.forEach((item, idx) => {
      $tbody.append(`
        <tr>
          <td><div class="fw-semibold small">${escapeHtml(item.name)}</div><div class="text-muted small">${formatPeso(item.price)} each</div></td>
          <td>
            <div class="qty-stepper">
              <button class="btn btn-sm btn-outline-secondary btn-qty-minus" data-idx="${idx}">-</button>
              <span class="mx-2">${item.qty}</span>
              <button class="btn btn-sm btn-outline-secondary btn-qty-plus" data-idx="${idx}">+</button>
            </div>
          </td>
          <td>${formatPeso(item.price * item.qty)}</td>
          <td><button class="btn-icon-action btn-remove-cart" data-idx="${idx}"><i class="bi bi-trash text-danger"></i></button></td>
        </tr>`);
    });
  }
  calculateCartTotals();
}

function newIdempotencyKey() {
  const bytes = new Uint8Array(16);
  window.crypto.getRandomValues(bytes);
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;
  const hex = Array.from(bytes, value => value.toString(16).padStart(2, "0")).join("");
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}

function calculateCartTotals() {
  const subtotal = cart.reduce((sum, item) => sum + item.price * item.qty, 0);
  const discount = parseFloat($("#cartDiscount").val()) || 0;
  $("#cartDiscount").attr("max", subtotal.toFixed(2));
  const total = Math.max(subtotal - Math.min(Math.max(discount, 0), subtotal), 0);
  $("#cartSubtotal").text(formatPeso(subtotal));
  $("#cartTotal").text(formatPeso(total));
}

function initSalesPage() {
  if (!$("#salesPage").length) return;
  if (getSession()?.role === "Staff") {
    window.location.replace("inventory.php");
    return;
  }
  renderPOSProducts();
  renderCustomerSelect();
  renderCart();
  renderPOSRecentTransactions();

  function showSaleDetails(saleId) {
    const sale = getData(DB.SALES).find(item => String(item.id) === saleId);
    if (!sale) {
      showToast("That sale could not be found.", "warning");
      return;
    }

    $("#saleDetailsCode").text(sale.id);
    $("#saleDetailsDate").text(formatDate(sale.date));
    $("#saleDetailsCustomer").text(sale.customer || "Walk-in Customer");
    $("#saleDetailsCashier").text(sale.cashier || "Unknown");
    $("#saleDetailsPayment").text(sale.paymentMethod || "Cash");
    $("#saleDetailsStatus").text(sale.status || "Completed");
    $("#saleDetailsSubtotal").text(formatPeso(sale.subtotal));
    $("#saleDetailsDiscount").text(formatPeso(sale.discount));
    $("#saleDetailsTotal").text(formatPeso(sale.total));

    const itemRows = (sale.details || []).map(item => {
      const unitPrice = Number(item.unitPrice);
      const quantity = Number(item.quantity);
      return `<tr>
        <td><strong>${escapeHtml(item.name)}</strong></td>
        <td class="text-center">${quantity}</td>
        <td class="text-end">${formatPeso(unitPrice)}</td>
        <td class="text-end">${formatPeso(unitPrice * quantity)}</td>
      </tr>`;
    }).join("");
    $("#saleDetailsItems").html(itemRows || '<tr><td colspan="4" class="text-center text-muted py-3">No product details available</td></tr>');

    const $voidInfo = $("#saleDetailsVoidInfo");
    if (sale.status === "Voided") {
      const voidReason = sale.voidReason ? ` Reason: ${escapeHtml(sale.voidReason)}.` : "";
      const voidDate = sale.voidedAt ? ` Voided on ${formatDate(sale.voidedAt)}.` : "";
      $voidInfo.html(`<strong>This sale was voided.</strong>${voidDate}${voidReason}`).removeClass("d-none");
    } else {
      $voidInfo.empty().addClass("d-none");
    }

    bootstrap.Modal.getOrCreateInstance(document.getElementById("saleDetailsModal")).show();
  }

  $(document).on("click", ".btn-view-sale", function () {
    showSaleDetails(String($(this).data("sale-id")));
  });

  const saleIdFromUrl = new URLSearchParams(window.location.search).get("saleId");
  if (saleIdFromUrl) {
    const sale = getData(DB.SALES).find(item => String(item.id) === saleIdFromUrl);
    if (sale) showSaleDetails(saleIdFromUrl);
  }

  $("#btnPosFocus").on("click", function () {
    const enabled = !document.body.classList.contains("pos-focus-mode");
    document.body.classList.toggle("pos-focus-mode", enabled);
    $(this)
      .attr("aria-pressed", String(enabled))
      .html(enabled
        ? '<i class="bi bi-fullscreen-exit"></i> Exit focus mode'
        : '<i class="bi bi-arrows-fullscreen"></i> Focus POS');
    if (enabled) $("#posProductSearch").trigger("focus");
  });

  $("#posProductSearch").on("input", renderPOSProducts);
  $("#cartDiscount").on("input", function () {
    pendingSaleKey = null;
    calculateCartTotals();
  });
  $("#posCustomerSelect, #posPaymentMethod").on("change", function () {
    pendingSaleKey = null;
  });

  $(document).on("click", ".btn-add-to-cart", function () {
    if (saleSubmitting) return;
    const id = Number($(this).data("id"));
    const product = getData(DB.PRODUCTS).find(p => p.id === id);
    if (!product || product.stock <= 0) return;

    const existing = cart.find(item => item.id === id);
    if (existing) {
      if (existing.qty + 1 > product.stock) { showToast("Not enough stock available.", "warning"); return; }
      existing.qty++;
    } else {
      cart.push({ id: product.id, name: product.name, price: product.price, qty: 1, maxStock: product.stock });
    }
    pendingSaleKey = null;
    renderCart();
    showToast(product.name + " added to cart.", "info");
  });

  $(document).on("click", ".btn-qty-plus", function () {
    if (saleSubmitting) return;
    const idx = $(this).data("idx");
    if (cart[idx].qty + 1 > cart[idx].maxStock) { showToast("Not enough stock available.", "warning"); return; }
    cart[idx].qty++;
    pendingSaleKey = null;
    renderCart();
  });
  $(document).on("click", ".btn-qty-minus", function () {
    if (saleSubmitting) return;
    const idx = $(this).data("idx");
    cart[idx].qty--;
    if (cart[idx].qty <= 0) cart.splice(idx, 1);
    pendingSaleKey = null;
    renderCart();
  });
  $(document).on("click", ".btn-remove-cart", function () {
    if (saleSubmitting) return;
    const idx = $(this).data("idx");
    cart.splice(idx, 1);
    pendingSaleKey = null;
    renderCart();
  });

  $("#btnClearCart").on("click", function () {
    if (saleSubmitting || cart.length === 0) return;
    if (confirm("Clear all items from the cart?")) { cart = []; pendingSaleKey = null; renderCart(); }
  });

  $("#btnCompleteSale").on("click", function () {
    if (saleSubmitting) return;
    if (cart.length === 0) { showToast("Your cart is empty.", "warning"); return; }
    const subtotal = cart.reduce((sum, item) => sum + item.price * item.qty, 0);
    const discount = parseFloat($("#cartDiscount").val()) || 0;
    if (discount < 0) { showToast("Discount cannot be negative.", "warning"); return; }
    if (discount > subtotal) { showToast("Discount cannot exceed the subtotal.", "warning"); return; }
    pendingSaleKey = pendingSaleKey || newIdempotencyKey();
    const customerId = $("#posCustomerSelect").val();
    const customer = customerId === "walkin"
      ? "Walk-in Customer"
      : (getData(DB.CUSTOMERS).find(item => String(item.id) === String(customerId))?.name || "Selected customer");
    $("#confirmSaleCustomer").text(customer);
    $("#confirmSalePayment").text($("#posPaymentMethod").val());
    $("#confirmSaleItems").html(cart.map(item =>
      `<tr><td>${escapeHtml(item.name)}</td><td>${item.qty}</td><td class="text-end">${formatPeso(item.price * item.qty)}</td></tr>`
    ).join(""));
    $("#confirmSaleSubtotal").text(formatPeso(subtotal));
    $("#confirmSaleDiscount").text(formatPeso(discount));
    $("#confirmSaleTotal").text(formatPeso(subtotal - discount));
    bootstrap.Modal.getOrCreateInstance(document.getElementById("confirmSaleModal")).show();
  });

  $("#btnConfirmSale").on("click", async function () {
    if (saleSubmitting || !cart.length || !pendingSaleKey) return;
    const $btn = $("#btnCompleteSale");
    const customerId = $("#posCustomerSelect").val();
    const paymentMethod = $("#posPaymentMethod").val();
    const idempotencyKey = pendingSaleKey;
    saleSubmitting = true;
    bootstrap.Modal.getInstance(document.getElementById("confirmSaleModal")).hide();
    $btn.find(".btn-text").addClass("d-none");
    $btn.find(".spinner-border").removeClass("d-none");
    $btn.prop("disabled", true);

    try {
      const result = await requestApi("sale-create", {
        items: cart.map(item => ({ id: item.id, qty: item.qty })),
        customerId,
        discount: $("#cartDiscount").val() || "0",
        paymentMethod,
        idempotencyKey
      });
      lastReceipt = {
        id: result.sale.id,
        items: result.sale.items.map(item => ({
          name: item.name,
          quantity: Number(item.quantity),
          unitPrice: Number(item.unitPrice),
          amount: Number(item.unitPrice) * Number(item.quantity)
        })),
        customer: result.sale.customer,
        cashier: result.sale.cashier,
        paymentMethod: result.sale.paymentMethod,
        subtotal: Number(result.sale.subtotal),
        discount: Number(result.sale.discount),
        total: Number(result.sale.total),
        date: new Date(String(result.sale.date).replace(" ", "T"))
      };
      await loadStore();
      cart = [];
      pendingSaleKey = null;
      $("#cartDiscount").val(0);
      renderCart();
      renderPOSProducts();
      renderCustomerSelect();
      renderPOSRecentTransactions();
      renderInventoryTable();

      $("#successSaleId").text(lastReceipt.id);
      $("#successSaleTotal").text(formatPeso(lastReceipt.total));
      new bootstrap.Modal(document.getElementById("saleSuccessModal")).show();
    } catch (error) {
      showToast(error.message, "danger");
    } finally {
      saleSubmitting = false;
      $btn.find(".btn-text").removeClass("d-none");
      $btn.find(".spinner-border").addClass("d-none");
      $btn.prop("disabled", false);
    }
  });

  $("#btnPrintReceipt").on("click", function () {
    if (!lastReceipt) return;
    const receiptWindow = window.open("", "_blank", "width=420,height=720");
    if (!receiptWindow) {
      showToast("Allow pop-ups to view and print the receipt.", "warning");
      return;
    }
    const itemRows = lastReceipt.items.map(item => `
      <tr><td>${escapeHtml(item.name)}<br><small>${item.quantity} × ${formatPeso(item.unitPrice)}</small></td>
      <td class="amount">${formatPeso(item.amount)}</td></tr>`).join("");
    receiptWindow.document.open();
    receiptWindow.document.write(`<!doctype html><html><head><meta charset="utf-8"><title>Receipt ${escapeHtml(lastReceipt.id)}</title>
      <style>
        body{font:14px Arial,sans-serif;color:#111;max-width:360px;margin:24px auto;padding:0 12px}
        h1,p{text-align:center;margin:4px 0}h1{font-size:20px}.muted{color:#555;font-size:12px}
        table{width:100%;border-collapse:collapse;margin:18px 0}td{padding:7px 0;border-bottom:1px dashed #bbb;vertical-align:top}
        .amount{text-align:right;white-space:nowrap}.summary div{display:flex;justify-content:space-between;margin:6px 0}
        .total{font-weight:bold;font-size:18px;border-top:1px solid #111;padding-top:8px}
        @media print{body{margin:0 auto;padding:0}}
      </style></head><body>
      <h1>RYAN Store</h1><p class="muted">Sales receipt</p><hr>
      <p><strong>${escapeHtml(lastReceipt.id)}</strong></p><p class="muted">${escapeHtml(lastReceipt.date.toLocaleString("en-PH"))}</p>
      <p>Customer: ${escapeHtml(lastReceipt.customer)}</p><p>Cashier: ${escapeHtml(lastReceipt.cashier)}</p>
      <p>Payment: ${escapeHtml(lastReceipt.paymentMethod)}</p>
      <table><tbody>${itemRows}</tbody></table>
      <div class="summary"><div><span>Subtotal</span><strong>${formatPeso(lastReceipt.subtotal)}</strong></div>
      <div><span>Discount</span><strong>${formatPeso(lastReceipt.discount)}</strong></div>
      <div class="total"><span>Total</span><strong>${formatPeso(lastReceipt.total)}</strong></div></div>
      <p class="muted" style="margin-top:24px">Thank you for shopping with us!</p>
      </body></html>`);
    receiptWindow.document.close();
    setTimeout(() => {
      receiptWindow.focus();
      receiptWindow.print();
    }, 250);
  });
}

function renderPOSRecentTransactions() {
  const $tbody = $("#posRecentTable tbody");
  if (!$tbody.length) return;
  const sales = [...getData(DB.SALES)].sort((a, b) => new Date(b.date) - new Date(a.date)).slice(0, 8);
  $tbody.empty();
  sales.forEach(s => {
    const voidButton = getSession()?.role === "Admin" && s.status !== "Voided"
      ? `<button class="btn btn-sm btn-outline-danger btn-void-sale" data-sale-id="${escapeHtml(s.id)}">Void</button>`
      : "";
    $tbody.append(`<tr>
      <td><strong>${escapeHtml(s.id)}</strong></td>
      <td>${escapeHtml(s.customer)}</td>
      <td>${s.items}</td>
      <td>${formatPeso(s.total)}</td>
      <td>${escapeHtml(s.paymentMethod || "Cash")}</td>
      <td>${escapeHtml(s.status || "Completed")}</td>
      <td>${escapeHtml(s.cashier)}</td>
      <td>${formatDate(s.date)}</td>
      <td class="text-nowrap">
        <button class="btn btn-sm btn-outline-primary btn-view-sale" data-sale-id="${escapeHtml(s.id)}" title="View transaction details">
          <i class="bi bi-eye"></i> View
        </button>
        ${voidButton}
      </td>
    </tr>`);
  });
}

function initSaleVoiding() {
  $(document).on("click", ".btn-void-sale", function () {
    const saleId = $(this).data("sale-id");
    $("#voidSaleId").val(saleId);
    $("#voidSaleCode").text(saleId);
    $("#voidSaleReason").val("");
    bootstrap.Modal.getOrCreateInstance(document.getElementById("voidSaleModal")).show();
  });
  $("#voidSaleForm").on("submit", async function (event) {
    event.preventDefault();
    try {
      await requestApi("sale-void", {
        saleId: $("#voidSaleId").val(),
        reason: $("#voidSaleReason").val().trim()
      });
      window.location.reload();
    } catch (error) {
      showToast(error.message, "danger");
    }
  });
}

/* ---------------------------------------------------------
   9. CUSTOMERS PAGE
   --------------------------------------------------------- */
function renderCustomersTable() {
  const $tbody = $("#customersTable tbody");
  if (!$tbody.length) return;
  const customers = getData(DB.CUSTOMERS);
  const search = ($("#customerSearch").val() || "").toLowerCase();
  const filtered = customers.filter(c => c.name.toLowerCase().includes(search) || c.contact.includes(search));

  $tbody.empty();
  if (filtered.length === 0) {
    $tbody.append('<tr><td colspan="6" class="text-center text-muted py-4">No customers found</td></tr>');
    return;
  }
  filtered.forEach((c, idx) => {
    const deleteAction = getSession()?.role === "Admin"
      ? `<button class="btn-icon-action btn-delete-customer" data-id="${c.id}" title="Deactivate"><i class="bi bi-trash text-danger"></i></button>`
      : "";
    $tbody.append(`
      <tr>
        <td>${idx + 1}</td>
        <td><strong>${escapeHtml(c.name)}</strong><div class="text-muted small">${escapeHtml(c.address || "")}</div></td>
        <td>${escapeHtml(c.contact)}</td>
        <td>${formatPeso(c.totalPurchases)}</td>
        <td>${c.lastPurchase ? formatDate(c.lastPurchase) : "—"}</td>
        <td class="text-end">
          <button class="btn-icon-action btn-edit-customer" data-id="${c.id}" title="Edit"><i class="bi bi-pencil text-primary"></i></button>
          ${deleteAction}
        </td>
      </tr>`);
  });
}

function initCustomersPage() {
  if (!$("#customersPage").length) return;
  if (getSession()?.role === "Staff") {
    window.location.replace("inventory.php");
    return;
  }
  renderCustomersTable();
  $("#customerSearch").on("input", renderCustomersTable);

  $("#btnAddCustomer").on("click", function () {
    $("#customerForm")[0].reset();
    $("#customerId").val("");
    $("#customerModalLabel").text("Add Customer");
  });

  $(document).on("click", ".btn-edit-customer", function () {
    const id = Number($(this).data("id"));
    const c = getData(DB.CUSTOMERS).find(x => x.id === id);
    if (!c) return;
    $("#customerModalLabel").text("Edit Customer");
    $("#customerId").val(c.id);
    $("#customerName").val(c.name);
    $("#customerContact").val(c.contact);
    $("#customerAddress").val(c.address || "");
    new bootstrap.Modal(document.getElementById("customerModal")).show();
  });

  $("#customerForm").on("submit", async function (e) {
    e.preventDefault();
    const $btn = $("#btnSaveCustomer");
    $btn.find(".btn-text").addClass("d-none");
    $btn.find(".spinner-border").removeClass("d-none");
    $btn.prop("disabled", true);

    try {
      const id = $("#customerId").val();
      await requestApi("customer-save", {
        id: id || 0,
        name: $("#customerName").val().trim(),
        contact: $("#customerContact").val().trim(),
        address: $("#customerAddress").val().trim()
      });
      await loadStore();
      bootstrap.Modal.getInstance(document.getElementById("customerModal")).hide();
      renderCustomersTable();
      renderCustomerSelect();
      showToast(id ? "Customer updated successfully!" : "Customer added successfully!", "success");
    } catch (error) {
      showToast(error.message, "danger");
    } finally {
      $btn.find(".btn-text").removeClass("d-none");
      $btn.find(".spinner-border").addClass("d-none");
      $btn.prop("disabled", false);
    }
  });

  let deleteId = null;
  $(document).on("click", ".btn-delete-customer", function () {
    deleteId = Number($(this).data("id"));
    const c = getData(DB.CUSTOMERS).find(x => x.id === deleteId);
    $("#deleteCustomerName").text(c ? c.name : "");
    new bootstrap.Modal(document.getElementById("deleteCustomerModal")).show();
  });
  $("#confirmDeleteCustomer").on("click", async function () {
    try {
      await requestApi("customer-delete", { id: deleteId });
      await loadStore();
      bootstrap.Modal.getInstance(document.getElementById("deleteCustomerModal")).hide();
      renderCustomersTable();
      renderCustomerSelect();
      showToast("Customer deleted successfully!", "success");
    } catch (error) {
      showToast(error.message, "danger");
    }
  });
}

/* ---------------------------------------------------------
   10. REPORTS PAGE
   --------------------------------------------------------- */
function initReportsPage() {
  if (!$("#reportsPage").length) return;
  if (getSession()?.role === "Staff") {
    window.location.replace("inventory.php");
    return;
  }

  function renderReports(range) {
    const sales = getData(DB.SALES);
    const now = new Date();
    const sameDay = (left, right) => left.getFullYear() === right.getFullYear() &&
      left.getMonth() === right.getMonth() && left.getDate() === right.getDate();
    const filtered = sales.filter(sale => {
      const date = new Date(sale.date);
      if (range === "daily") return sameDay(date, now);
      if (range === "weekly") {
        const weekStart = new Date(now.getFullYear(), now.getMonth(), now.getDate() - 6);
        return date >= weekStart && date <= now;
      }
      if (range === "monthly") return date.getMonth() === now.getMonth() && date.getFullYear() === now.getFullYear();
      return date.getFullYear() === now.getFullYear();
    });

    const completed = filtered.filter(s => s.status !== "Voided");
    const total = completed.reduce((s, x) => s + x.total, 0);
    const itemsSold = completed.reduce((s, x) => s + x.items, 0);
    const avg = completed.length ? total / completed.length : 0;

    $("#repTotalSales").text(formatPeso(total));
    $("#repTransactions").text(completed.length);
    $("#repItemsSold").text(itemsSold);
    $("#repAvgSale").text(formatPeso(avg));

    const $tbody = $("#reportTransactionsTable tbody").empty();
    [...filtered].sort((a, b) => new Date(b.date) - new Date(a.date)).forEach(s => {
      const voidButton = getSession()?.role === "Admin" && s.status !== "Voided"
        ? `<button class="btn btn-sm btn-outline-danger btn-void-sale" data-sale-id="${escapeHtml(s.id)}">Void</button>`
        : "";
      const actionCellClass = getSession()?.role === "Admin" ? "" : "d-none";
      $tbody.append(`<tr><td><strong>${escapeHtml(s.id)}</strong></td><td>${formatDate(s.date)}</td><td>${escapeHtml(s.customer)}</td><td>${s.items}</td><td>${escapeHtml(s.cashier)}</td><td>${escapeHtml(s.paymentMethod || "Cash")}</td><td>${formatPeso(s.total)}</td><td>${escapeHtml(s.status || "Completed")}</td><td class="${actionCellClass}">${voidButton}</td></tr>`);
    });

    const canvas = document.getElementById("reportsChart");
    if (canvas) {
      const ctx = canvas.getContext("2d");
      const labels = [];
      const totals = [];
      const chartSales = completed;
      if (range === "daily") {
        for (let hour = 0; hour < 24; hour++) {
          labels.push(hour % 6 === 0 ? `${String(hour).padStart(2, "0")}:00` : "");
          totals.push(chartSales.filter(sale => {
            const date = new Date(sale.date);
            return sameDay(date, now) && date.getHours() === hour;
          }).reduce((sum, sale) => sum + sale.total, 0));
        }
      } else if (range === "yearly") {
        for (let month = 0; month < 12; month++) {
          labels.push(new Date(now.getFullYear(), month, 1).toLocaleDateString("en-PH", { month: "short" }));
          totals.push(chartSales.filter(sale => {
            const date = new Date(sale.date);
            return date.getFullYear() === now.getFullYear() && date.getMonth() === month;
          }).reduce((sum, sale) => sum + sale.total, 0));
        }
      } else {
        const count = range === "monthly" ? new Date(now.getFullYear(), now.getMonth() + 1, 0).getDate() : 7;
        const start = range === "monthly"
          ? new Date(now.getFullYear(), now.getMonth(), 1)
          : new Date(now.getFullYear(), now.getMonth(), now.getDate() - 6);
        for (let index = 0; index < count; index++) {
          const date = new Date(start.getFullYear(), start.getMonth(), start.getDate() + index);
          labels.push(range === "monthly"
            ? (index === 0 || (index + 1) % 5 === 0 || index === count - 1 ? String(index + 1) : "")
            : date.toLocaleDateString("en-PH", { weekday: "short" }));
          totals.push(chartSales.filter(sale => sameDay(new Date(sale.date), date))
            .reduce((sum, sale) => sum + sale.total, 0));
        }
      }
      drawBarChart(ctx, canvas, labels, totals, "#1976D2");
    }
  }

  const products = getData(DB.PRODUCTS);
  const lowStock = products.filter(p => p.stock <= 10).sort((a, b) => a.stock - b.stock);
  const $lowTbody = $("#reportLowStockTable tbody").empty();
  lowStock.forEach(p => {
    const status = getStockStatus(p.stock);
    $lowTbody.append(`<tr><td>${escapeHtml(p.name)}</td><td>${p.stock}</td><td><span class="badge-status ${statusBadgeClass(status)}">${status}</span></td></tr>`);
  });

  $(".btn-group [data-range]").on("click", function () {
    $(".btn-group [data-range]").removeClass("active");
    $(this).addClass("active");
    renderReports($(this).data("range"));
  });

  $("#btnPrintReport").on("click", function () { window.print(); });

  renderReports("daily");
}

/* ---------------------------------------------------------
   11. USER MANAGEMENT PAGE (Admin only)
   --------------------------------------------------------- */
function renderUsersTable() {
  const $tbody = $("#usersTable tbody");
  if (!$tbody.length) return;
  const users = getData(DB.USERS);
  const search = ($("#userSearch").val() || "").toLowerCase();
  const roleFilter = $("#roleFilter").val();
  const filtered = users.filter(u => u.username.toLowerCase().includes(search) && (!roleFilter || u.role === roleFilter));

  $tbody.empty();
  filtered.forEach((u, idx) => {
    $tbody.append(`
      <tr>
        <td>${idx + 1}</td>
        <td><strong>${escapeHtml(u.username)}</strong></td>
        <td>${escapeHtml(u.fullName)}</td>
        <td><span class="badge-status badge-primary">${u.role}</span></td>
        <td><span class="badge-status ${statusBadgeClass(u.status)}">${u.status}</span></td>
        <td>${formatDate(u.dateAdded)}</td>
        <td class="text-end">
          <button class="btn-icon-action btn-edit-user" data-id="${u.id}" title="Edit"><i class="bi bi-pencil text-primary"></i></button>
          <button class="btn-icon-action btn-delete-user" data-id="${u.id}" title="Delete"><i class="bi bi-trash text-danger"></i></button>
        </td>
      </tr>`);
  });
}

function renderPasswordResetRequests() {
  const $tbody = $("#passwordResetRequestsTable tbody");
  if (!$tbody.length) return;
  const requests = store.resetRequests || [];
  $tbody.empty();
  requests.forEach(request => {
    $tbody.append(`<tr><td>${escapeHtml(request.username)}</td><td>${formatDate(request.createdAt)}</td><td class="text-end"><button class="btn btn-sm btn-outline-primary btn-resolve-password-reset" data-id="${Number(request.id)}">Set password</button></td></tr>`);
  });
  $("#passwordResetRequestsEmpty").toggleClass("d-none", requests.length > 0);
  $("#passwordResetRequestsTable").closest(".table-responsive").toggleClass("d-none", requests.length === 0);
}

function renderAuditLogs() {
  const $tbody = $("#auditLogsTable tbody");
  if (!$tbody.length) return;
  $tbody.empty();
  (store.auditLogs || []).forEach(event => {
    const record = [event.entityType, event.entityId].filter(Boolean).join(" ");
    const dateTime = new Date(event.createdAt).toLocaleString("en-PH");
    $tbody.append(`<tr><td>${escapeHtml(dateTime)}</td><td>${escapeHtml(event.actor)}</td><td>${escapeHtml(event.action)}</td><td>${escapeHtml(record)}</td></tr>`);
  });
}

function initUsersPage() {
  if (!$("#usersPage").length) return;
  const session = getSession();

  if (!session || session.role !== "Admin") {
    $("#accessDeniedWrap").removeClass("d-none");
    $("#usersContentWrap").addClass("d-none");
    return;
  }

  renderUsersTable();
  renderPasswordResetRequests();
  renderAuditLogs();
  $("#userSearch, #roleFilter").on("input change", renderUsersTable);

  $("#btnSystemBackup").on("click", async function () {
    const $btn = $(this);
    $btn.find(".btn-text").addClass("d-none");
    $btn.find(".spinner-border").removeClass("d-none");
    $btn.prop("disabled", true);

    try {
      const response = await fetch(API_BASE_URL + "/admin/backup", {
        headers: { Authorization: "Bearer " + accessToken },
        cache: "no-store"
      });
      if (!response.ok) {
        const result = await response.json().catch(() => ({ error: "Unable to create the backup." }));
        throw new Error(result.error || "Unable to create the backup.");
      }

      const blob = await response.blob();
      const disposition = response.headers.get("Content-Disposition") || "";
      const filenameMatch = disposition.match(/filename="?([^";]+)"?/i);
      const filename = filenameMatch ? filenameMatch[1] : `ryan_store_backup_${new Date().toISOString().slice(0, 10)}.json`;
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
      showToast("Database backup downloaded successfully.", "success");
    } catch (error) {
      showToast(error.message, "danger");
    } finally {
      $btn.find(".btn-text").removeClass("d-none");
      $btn.find(".spinner-border").addClass("d-none");
      $btn.prop("disabled", false);
    }
  });

  $("#btnRestoreBackup").on("click", function () {
    const fileInput = document.getElementById("restoreBackupFile");
    const file = fileInput.files && fileInput.files[0];
    if (!file) {
      showToast("Choose a JSON backup file first.", "warning");
      return;
    }
    if (!/\.json$/i.test(file.name)) {
      showToast("Choose a valid .json backup file.", "warning");
      return;
    }
    $("#restoreBackupFilename").text(file.name);
    bootstrap.Modal.getOrCreateInstance(document.getElementById("restoreBackupModal")).show();
  });

  $("#btnConfirmRestoreBackup").on("click", async function () {
    const fileInput = document.getElementById("restoreBackupFile");
    const file = fileInput.files && fileInput.files[0];
    if (!file) return;

    const $btn = $(this);
    $btn.find(".btn-text").addClass("d-none");
    $btn.find(".spinner-border").removeClass("d-none");
    $btn.prop("disabled", true);

    try {
      const formData = new FormData();
      formData.append("backup", file);
      const response = await fetch(API_BASE_URL + "/admin/backup/restore", {
        method: "POST",
        headers: { Authorization: "Bearer " + accessToken },
        body: formData
      });
      const result = await response.json().catch(() => ({ error: "Restore failed." }));
      if (!response.ok) throw new Error(result.error || "Restore failed.");

      bootstrap.Modal.getInstance(document.getElementById("restoreBackupModal")).hide();
      await loadStore();
      renderUsersTable();
      renderPasswordResetRequests();
      renderAuditLogs();
      $("#restoreBackupFile").val("");
      showToast("Database backup restored successfully.", "success");
    } catch (error) {
      showToast(error.message, "danger");
    } finally {
      $btn.find(".btn-text").removeClass("d-none");
      $btn.find(".spinner-border").addClass("d-none");
      $btn.prop("disabled", false);
    }
  });

  $("#btnAddUser").on("click", function () {
    $("#userForm")[0].reset();
    $("#userId").val("");
    $("#userModalLabel").text("Add User");
    $("#userPassword").prop("required", true).attr("minlength", 12);
  });

  $(document).on("click", ".btn-edit-user", function () {
    const id = Number($(this).data("id"));
    const u = getData(DB.USERS).find(x => x.id === id);
    if (!u) return;
    $("#userModalLabel").text("Edit User");
    $("#userId").val(u.id);
    $("#userFullName").val(u.fullName);
    $("#userUsername").val(u.username);
    $("#userPassword").val("").prop("required", false).attr("minlength", 12);
    $("#userRole").val(u.role);
    $("#userStatus").val(u.status);
    new bootstrap.Modal(document.getElementById("userModal")).show();
  });

  $("#userForm").on("submit", async function (e) {
    e.preventDefault();
    const $btn = $("#btnSaveUser");
    $btn.find(".btn-text").addClass("d-none");
    $btn.find(".spinner-border").removeClass("d-none");
    $btn.prop("disabled", true);

    try {
      const id = $("#userId").val();
      await requestApi("user-save", {
        id: id || 0,
        fullName: $("#userFullName").val().trim(),
        username: $("#userUsername").val().trim(),
        password: $("#userPassword").val(),
        role: $("#userRole").val(),
        status: $("#userStatus").val()
      });
      await loadStore();
      bootstrap.Modal.getInstance(document.getElementById("userModal")).hide();
      renderUsersTable();
      renderPasswordResetRequests();
      renderAuditLogs();
      showToast(id ? "User updated successfully!" : "User added successfully!", "success");
    } catch (error) {
      showToast(error.message, "danger");
    } finally {
      $btn.find(".btn-text").removeClass("d-none");
      $btn.find(".spinner-border").addClass("d-none");
      $btn.prop("disabled", false);
    }
  });

  let deleteId = null;
  $(document).on("click", ".btn-delete-user", function () {
    deleteId = Number($(this).data("id"));
    const u = getData(DB.USERS).find(x => x.id === deleteId);
    if (u && u.username === session.username) { showToast("You cannot delete your own account.", "warning"); return; }
    $("#deleteUserName").text(u ? u.username : "");
    new bootstrap.Modal(document.getElementById("deleteUserModal")).show();
  });
  $("#btnConfirmDeleteUser").on("click", async function () {
    try {
      await requestApi("user-delete", { id: deleteId });
      await loadStore();
      bootstrap.Modal.getInstance(document.getElementById("deleteUserModal")).hide();
      renderUsersTable();
      renderAuditLogs();
      showToast("User deactivated successfully!", "success");
    } catch (error) {
      showToast(error.message, "danger");
    }
  });

  $(document).on("click", ".btn-resolve-password-reset", function () {
    $("#passwordResetRequestId").val($(this).data("id"));
    $("#passwordResetNewPassword").val("");
    bootstrap.Modal.getOrCreateInstance(document.getElementById("passwordResetModal")).show();
  });
  $("#passwordResetForm").on("submit", async function (event) {
    event.preventDefault();
    try {
      await requestApi("password-reset-resolve", {
        requestId: $("#passwordResetRequestId").val(),
        password: $("#passwordResetNewPassword").val()
      });
      bootstrap.Modal.getInstance(document.getElementById("passwordResetModal")).hide();
      await loadStore();
      renderPasswordResetRequests();
      renderAuditLogs();
      showToast("Password updated. Inform the user through a separate trusted channel.", "success");
    } catch (error) {
      showToast(error.message, "danger");
    }
  });
}

/* ---------------------------------------------------------
   12. INIT — document ready
   --------------------------------------------------------- */
$(document).ready(async function () {
  const isLoginPage = $("body").hasClass("login-page");

  if (isLoginPage) {
    if (accessToken) {
      try {
        const response = await fetch(API_BASE_URL + "/auth/me", {
          headers: { Authorization: "Bearer " + accessToken },
          cache: "no-store"
        });
        if (response.ok) {
          window.location.replace("dashboard.php");
          return;
        }
        accessToken = null;
        sessionStorage.removeItem("ryan_access_token");
      } catch (_) {
        $("#loginAlert").removeClass("d-none alert-success").addClass("alert-danger")
          .text("Cannot connect to the store API. Check that the FastAPI service is running.");
      }
    }
    handleLogin();
    $("#forgotPasswordForm").on("submit", function (e) {
      e.preventDefault();
      requestApi("password-reset-request", { username: $("#forgotPasswordInput").val().trim() })
        .then(() => {
          bootstrap.Modal.getOrCreateInstance(document.getElementById("forgotPasswordModal")).hide();
          showToast("If the account can be identified, an administrator will review the reset request.", "info");
        })
        .catch(error => showToast(error.message, "danger"));
    });
    return;
  }

  try {
    await loadStore();
    requireAuth();
    applySessionToUI();
    setActiveNavLink();
    initSidebar();
    handleLogout();
    initSaleVoiding();

    initDashboard();
    initProductsPage();
    initInventoryPage();
    initSalesPage();
    initCustomersPage();
    initReportsPage();
    initUsersPage();

    $(window).on("resize", function () {
      renderSalesChart(getData(DB.SALES));
    });
  } catch (error) {
    if (error.status === 401) {
      window.location.replace("index.php");
      return;
    }
    $(".page-content").first().prepend(
      `<div class="alert alert-danger" role="alert">${escapeHtml(error.message)}</div>`
    );
  }
});
