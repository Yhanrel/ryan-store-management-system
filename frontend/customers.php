<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>RYAN Store - Customers</title>

<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">

<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">

<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css" rel="stylesheet">

<link rel="stylesheet" href="css/styles.css">
</head>

<body>

<div class="app-wrapper">

  <!-- ================= SIDEBAR ================= -->
  <aside class="sidebar" id="sidebar">

    <div class="sidebar-header">
      <img src="img/logo.svg" class="sidebar-logo" alt="RYAN Store Logo">
      <span class="sidebar-title">RYAN Store</span>
    </div>

    <nav class="sidebar-nav">

      <a href="dashboard.php" class="nav-link" data-page="dashboard">
        <i class="bi bi-speedometer2"></i>
        <span>Dashboard</span>
      </a>

      <a href="products.php" class="nav-link" data-page="products">
        <i class="bi bi-box-seam"></i>
        <span>Products</span>
      </a>

      <a href="inventory.php" class="nav-link" data-page="inventory">
        <i class="bi bi-clipboard-data"></i>
        <span>Inventory</span>
      </a>

      <a href="sales.php" class="nav-link" data-page="sales">
        <i class="bi bi-cart-check"></i>
        <span>Sales / POS</span>
      </a>

      <a href="customers.php" class="nav-link active" data-page="customers">
        <i class="bi bi-people"></i>
        <span>Customers</span>
      </a>

      <a href="reports.php" class="nav-link" data-page="reports">
        <i class="bi bi-graph-up"></i>
        <span>Reports</span>
      </a>

      <a href="users.php" class="nav-link" data-page="users">
        <i class="bi bi-person-gear"></i>
        <span>Users</span>
      </a>

    </nav>

    <div class="sidebar-footer">

      <a href="#" id="logoutBtn" class="nav-link text-danger">
        <i class="bi bi-box-arrow-right"></i>
        <span>Logout</span>
      </a>

    </div>

  </aside>


  <!-- Mobile Sidebar Overlay -->
  <div class="sidebar-overlay" id="sidebarOverlay"></div>


  <!-- ================= MAIN CONTENT ================= -->
  <div class="main-content">

    <!-- TOPBAR -->
    <header class="topbar">

      <button class="btn-toggle-sidebar" id="toggleSidebar">
        <i class="bi bi-list"></i>
      </button>

      <h1 class="page-title">Customers</h1>

      <div class="topbar-right">

        <div class="dropdown">

          <button class="btn-user" data-bs-toggle="dropdown">

            <div class="avatar">A</div>

            <div class="user-info">
              <div class="user-name" id="currentUserName">
                Admin
              </div>

              <div class="user-role" id="currentUserRole">
                Administrator
              </div>
            </div>

            <i class="bi bi-chevron-down small"></i>

          </button>

          <ul class="dropdown-menu dropdown-menu-end">

            <li>
              <a class="dropdown-item text-danger" href="#" id="logoutBtn2">
                <i class="bi bi-box-arrow-right"></i>
                Logout
              </a>
            </li>

          </ul>

        </div>

      </div>

    </header>


    <!-- ================= PAGE CONTENT ================= -->
    <main class="page-content" id="customersPage">

      <!-- PAGE HEADER -->
      <div class="page-header">

        <div>
          <h2>Customers</h2>

          <p class="text-muted mb-0">
            Manage your customer database.
          </p>
        </div>

        <button
          class="btn btn-primary-custom"
          data-bs-toggle="modal"
          data-bs-target="#customerModal"
          id="btnAddCustomer">

          <i class="bi bi-person-plus"></i>
          Add Customer

        </button>

      </div>


      <!-- SEARCH -->
      <div class="card filter-card">

        <div class="search-box">

          <i class="bi bi-search"></i>

          <input
            type="text"
            id="customerSearch"
            placeholder="Search by name or contact number..."
          >

        </div>

      </div>


      <!-- CUSTOMER TABLE -->
      <div class="card">

        <div class="table-responsive">

          <table
            class="table table-hover align-middle"
            id="customersTable">

            <thead>

              <tr>
                <th>#</th>
                <th>Name</th>
                <th>Contact Number</th>
                <th>Total Purchases</th>
                <th>Last Purchase</th>
                <th class="text-end">Actions</th>
              </tr>

            </thead>

            <tbody>
              <!-- Customer data will be inserted by JavaScript -->
            </tbody>

          </table>

        </div>

      </div>

    </main>

  </div>

</div>


<!-- ================================================= -->
<!-- ADD / EDIT CUSTOMER MODAL -->
<!-- ================================================= -->

<div
  class="modal fade"
  id="customerModal"
  tabindex="-1"
  aria-labelledby="customerModalLabel"
  aria-hidden="true">

  <div class="modal-dialog modal-dialog-centered">

    <div class="modal-content">

      <!-- Modal Header -->
      <div class="modal-header">

        <div>

          <h5 class="modal-title" id="customerModalLabel">
            Add Customer
          </h5>

          <p class="text-muted small mb-0">
            Enter the customer's information below.
          </p>

        </div>

        <button
          type="button"
          class="btn-close"
          data-bs-dismiss="modal">
        </button>

      </div>


      <!-- Modal Body -->
      <form id="customerForm">

        <div class="modal-body">

          <!-- Hidden Customer ID -->
          <input
            type="hidden"
            id="customerId">


          <!-- Customer Name -->
          <div class="mb-3">

            <label
              for="customerName"
              class="form-label">

              Customer Name
              <span class="text-danger">*</span>

            </label>

            <div class="input-group">

              <span class="input-group-text">
                <i class="bi bi-person"></i>
              </span>

              <input
                type="text"
                class="form-control"
                id="customerName"
                placeholder="Enter customer name"
                required>

            </div>

          </div>


          <!-- Contact Number -->
          <div class="mb-3">

            <label
              for="customerContact"
              class="form-label">

              Contact Number
              <span class="text-danger">*</span>

            </label>

            <div class="input-group">

              <span class="input-group-text">
                <i class="bi bi-telephone"></i>
              </span>

              <input
                type="tel"
                class="form-control"
                id="customerContact"
                placeholder="09XX XXX XXXX"
                required>

            </div>

          </div>


          <!-- Address -->
          <div class="mb-3">

            <label
              for="customerAddress"
              class="form-label">

              Address
              <span class="text-muted">
                (Optional)
              </span>

            </label>

            <div class="input-group">

              <span class="input-group-text">
                <i class="bi bi-geo-alt"></i>
              </span>

              <textarea
                class="form-control"
                id="customerAddress"
                rows="3"
                placeholder="Enter customer address">
              </textarea>

            </div>

          </div>

        </div>


        <!-- Modal Footer -->
        <div class="modal-footer">

          <button
            type="button"
            class="btn btn-light"
            data-bs-dismiss="modal">

            Cancel

          </button>

          <button
            type="submit"
            class="btn btn-primary-custom"
            id="btnSaveCustomer">

            <span class="btn-text"><i class="bi bi-check-lg me-1"></i>Save Customer</span>
            <span class="spinner-border spinner-border-sm d-none" role="status"></span>

          </button>

        </div>

      </form>

    </div>

  </div>

</div>


<!-- ================================================= -->
<!-- DELETE CUSTOMER MODAL -->
<!-- ================================================= -->

<div
  class="modal fade"
  id="deleteCustomerModal"
  tabindex="-1"
  aria-labelledby="deleteCustomerLabel"
  aria-hidden="true">

  <div class="modal-dialog modal-dialog-centered modal-sm">

    <div class="modal-content">

      <div class="modal-body text-center p-4">

        <div class="confirm-icon danger">
          <i class="bi bi-trash3"></i>
        </div>

        <h5 class="mt-3">
          Confirm Delete
        </h5>

        <p class="text-muted mb-4">
          Are you sure you want to deactivate
          <strong id="deleteCustomerName"></strong>?
          The customer will be hidden from new sales, while historical sales remain available.
        </p>

        <input
          type="hidden"
          id="deleteCustomerId">


        <div class="d-flex gap-2">

          <button
            type="button"
            class="btn btn-light flex-fill"
            data-bs-dismiss="modal">

            Cancel

          </button>

          <button
            type="button"
            class="btn btn-danger flex-fill"
            id="confirmDeleteCustomer">

            <i class="bi bi-trash3 me-1"></i>
            Deactivate

          </button>

        </div>

      </div>

    </div>

  </div>

</div>


<!-- ================= SCRIPTS ================= -->

<script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>

<script src="js/script.js?v=<?php echo filemtime(__DIR__ . '/js/script.js'); ?>"></script>

</body>
</html>