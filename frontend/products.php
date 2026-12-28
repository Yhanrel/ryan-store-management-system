<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>RYAN Store - Products</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css" rel="stylesheet">
<link rel="stylesheet" href="css/styles.css">
</head>
<body>

<div class="app-wrapper">
  <aside class="sidebar" id="sidebar">
    <div class="sidebar-header">
      <img src="img/logo.svg" class="sidebar-logo" alt="Logo">
      <span class="sidebar-title">RYAN Store</span>
    </div>
    <nav class="sidebar-nav">
      <a href="dashboard.php" class="nav-link" data-page="dashboard"><i class="bi bi-speedometer2"></i><span>Dashboard</span></a>
      <a href="products.php" class="nav-link" data-page="products"><i class="bi bi-box-seam"></i><span>Products</span></a>
      <a href="inventory.php" class="nav-link" data-page="inventory"><i class="bi bi-clipboard-data"></i><span>Inventory</span></a>
      <a href="sales.php" class="nav-link" data-page="sales"><i class="bi bi-cart-check"></i><span>Sales / POS</span></a>
      <a href="customers.php" class="nav-link" data-page="customers"><i class="bi bi-people"></i><span>Customers</span></a>
      <a href="reports.php" class="nav-link" data-page="reports"><i class="bi bi-graph-up"></i><span>Reports</span></a>
      <a href="users.php" class="nav-link" data-page="users"><i class="bi bi-person-gear"></i><span>Users</span></a>
    </nav>
    <div class="sidebar-footer">
      <a href="#" id="logoutBtn" class="nav-link text-danger"><i class="bi bi-box-arrow-right"></i><span>Logout</span></a>
    </div>
  </aside>
  <div class="sidebar-overlay" id="sidebarOverlay"></div>

  <div class="main-content">
    <header class="topbar">
      <button class="btn-toggle-sidebar" id="toggleSidebar"><i class="bi bi-list"></i></button>
      <h1 class="page-title">Products</h1>
      <div class="topbar-right">
        <div class="topbar-search"><i class="bi bi-search"></i><input type="text" placeholder="Search..."></div>
        <div class="dropdown">
          <button class="btn-user" data-bs-toggle="dropdown">
            <div class="avatar">A</div>
            <div class="user-info"><div class="user-name" id="currentUserName">Admin</div><div class="user-role" id="currentUserRole">Administrator</div></div>
            <i class="bi bi-chevron-down small"></i>
          </button>
          <ul class="dropdown-menu dropdown-menu-end">
            <li><a class="dropdown-item text-danger" href="#" id="logoutBtn2"><i class="bi bi-box-arrow-right"></i> Logout</a></li>
          </ul>
        </div>
      </div>
    </header>

    <main class="page-content" id="productsPage">
      <div class="page-header">
        <div><h2>Products</h2><p class="text-muted mb-0">Manage your store's product catalog.</p></div>
        <button class="btn btn-primary-custom" data-bs-toggle="modal" data-bs-target="#productModal" id="btnAddProduct">
          <i class="bi bi-plus-lg"></i> Add Product
        </button>
      </div>

      <div class="card filter-card">
        <div class="row g-2 align-items-center">
          <div class="col-md-5">
            <div class="search-box"><i class="bi bi-search"></i><input type="text" id="productSearch" placeholder="Search products by name..."></div>
          </div>
          <div class="col-md-3">
            <select class="form-select" id="categoryFilter"><option value="">All Categories</option></select>
          </div>
          <div class="col-md-3">
            <select class="form-select" id="statusFilterProduct">
              <option value="">All Status</option>
              <option value="Available">Available</option>
              <option value="Low Stock">Low Stock</option>
              <option value="Out of Stock">Out of Stock</option>
            </select>
          </div>
          <div class="col-md-1 text-md-end">
            <span class="badge bg-light text-dark border" id="productCount">0 items</span>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="table-responsive">
          <table class="table table-hover align-middle" id="productsTable">
            <thead><tr><th>#</th><th>Product Name</th><th>Category</th><th>Price</th><th>Stock</th><th>Status</th><th class="text-end">Actions</th></tr></thead>
            <tbody></tbody>
          </table>
        </div>
        <div class="empty-state d-none" id="productsEmptyState"><i class="bi bi-inbox"></i><p>No products found</p></div>
      </div>
    </main>
  </div>
</div>

<!-- Add/Edit Product Modal -->
<div class="modal fade" id="productModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <form id="productForm">
        <div class="modal-header">
          <h5 class="modal-title" id="productModalLabel">Add Product</h5>
          <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body">
          <input type="hidden" id="productId">
          <div class="mb-3">
            <label class="form-label">Product Name</label>
            <input type="text" class="form-control" id="productName" required>
          </div>
          <div class="mb-3">
            <label class="form-label">Category</label>
            <select class="form-select" id="productCategory" required></select>
          </div>
          <div class="row">
            <div class="col-6 mb-3">
              <label class="form-label">Price (₱)</label>
              <input type="number" class="form-control" id="productPrice" min="0" step="0.01" required>
            </div>
            <div class="col-6 mb-3" id="initialStockField">
              <label class="form-label" for="productStock">Initial batch quantity</label>
              <input type="number" class="form-control" id="productStock" min="0" value="0" required>
            </div>
          </div>
          <div class="row" id="initialBatchFields">
            <div class="col-md-6 mb-3">
              <label class="form-label" for="productBatchCode">Initial batch number</label>
              <input type="text" class="form-control" id="productBatchCode" maxlength="80">
            </div>
            <div class="col-md-6 mb-3">
              <label class="form-label" for="productReceivedOn">Received date</label>
              <input type="date" class="form-control" id="productReceivedOn">
            </div>
          </div>
          <div class="form-text" id="productStockHelp">Stock is managed by batches. Existing stock changes are made from Inventory.</div>
          <div class="mb-3 d-none" id="editStockHelp">
            <span class="form-text">Current stock: <strong id="productCurrentStock">0</strong>. Receive new batches from Inventory; stock cannot be edited here.</span>
          </div>
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-light" data-bs-dismiss="modal">Cancel</button>
          <button type="submit" class="btn btn-primary-custom" id="btnSaveProduct">
            <span class="btn-text">Save Product</span>
            <span class="spinner-border spinner-border-sm d-none"></span>
          </button>
        </div>
      </form>
    </div>
  </div>
</div>

<!-- Delete Product Modal -->
<div class="modal fade" id="deleteProductModal" tabindex="-1">
  <div class="modal-dialog">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title text-danger"><i class="bi bi-exclamation-triangle"></i> Confirm Delete</h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
      </div>
      <div class="modal-body">Are you sure you want to deactivate <strong id="deleteProductName"></strong>? The product will be removed from active inventory but historical records will be retained.</div>
      <div class="modal-footer">
        <button type="button" class="btn btn-light" data-bs-dismiss="modal">Cancel</button>
        <button type="button" class="btn btn-danger" id="btnConfirmDeleteProduct">Deactivate</button>
      </div>
    </div>
  </div>
</div>

<script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script src="js/script.js?v=<?php echo filemtime(__DIR__ . '/js/script.js'); ?>"></script>
</body>
</html>
