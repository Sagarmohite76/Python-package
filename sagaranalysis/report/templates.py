# Glassmorphic HTML template for SagarAnalysis report
REPORT_TEMPLATE = """
<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SagarAnalysis Report — {{ overview.num_rows }} Rows × {{ overview.num_columns }} Columns</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {
            /* Palette & Colors */
            --bg-page: radial-gradient(circle at 0% 0%, #f8fafc 0%, #e2e8f0 100%);
            --glass-bg: rgba(255, 255, 255, 0.45);
            --glass-border: rgba(255, 255, 255, 0.6);
            --glass-shadow: 0 10px 40px -10px rgba(15, 23, 42, 0.08);
            
            --text-primary: #0f172a;
            --text-secondary: #475569;
            --text-muted: #94a3b8;
            
            --primary: #6366f1;
            --primary-glow: rgba(99, 102, 241, 0.15);
            --primary-border: rgba(99, 102, 241, 0.3);
            
            --secondary: #14b8a6;
            --secondary-glow: rgba(20, 184, 166, 0.15);
            
            --accent: #f43f5e;
            --accent-glow: rgba(244, 63, 94, 0.15);
            
            --success: #10b981;
            --success-glow: rgba(16, 185, 129, 0.15);
            
            --warning: #f59e0b;
            --warning-glow: rgba(245, 158, 11, 0.15);

            --card-radius: 24px;
            --inner-radius: 16px;
            --sidebar-width: 280px;
            --border-color: rgba(226, 232, 240, 0.8);
            --font-display: 'Outfit', sans-serif;
            --font-body: 'Plus Jakarta Sans', sans-serif;
        }

        [data-theme="dark"] {
            --bg-page: radial-gradient(circle at 0% 0%, #0b0f19 0%, #030712 100%);
            --glass-bg: rgba(15, 23, 42, 0.65);
            --glass-border: rgba(255, 255, 255, 0.03);
            --glass-shadow: 0 20px 50px -15px rgba(0, 0, 0, 0.4);
            
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --text-muted: #475569;
            
            --primary: #818cf8;
            --primary-glow: rgba(129, 140, 248, 0.2);
            --primary-border: rgba(129, 140, 248, 0.4);
            
            --secondary: #2dd4bf;
            --secondary-glow: rgba(45, 212, 191, 0.2);
            
            --accent: #fb7185;
            --accent-glow: rgba(251, 113, 133, 0.2);
            
            --success: #34d399;
            --success-glow: rgba(52, 211, 153, 0.2);
            
            --warning: #fbbf24;
            --warning-glow: rgba(251, 191, 36, 0.2);
            
            --border-color: rgba(255, 255, 255, 0.05);
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: var(--font-body);
            transition: background 0.3s ease, border-color 0.3s ease, color 0.3s ease, box-shadow 0.3s ease;
        }

        body {
            background: var(--bg-page);
            background-attachment: fixed;
            min-height: 100vh;
            color: var(--text-primary);
            display: flex;
            overflow: hidden;
        }

        /* Glassmorphism Panel */
        .glass-panel {
            background: var(--glass-bg);
            backdrop-filter: blur(24px);
            -webkit-backdrop-filter: blur(24px);
            border: 1px solid var(--glass-border);
            box-shadow: var(--glass-shadow);
            border-radius: var(--card-radius);
        }

        /* Layout Structure */
        #sidebar {
            width: var(--sidebar-width);
            height: 100vh;
            position: fixed;
            left: 0;
            top: 0;
            display: flex;
            flex-direction: column;
            padding: 40px 24px;
            z-index: 100;
            border-radius: 0 var(--card-radius) var(--card-radius) 0;
            border-left: none;
            border-top: none;
            border-bottom: none;
        }

        #main-content {
            margin-left: var(--sidebar-width);
            flex: 1;
            height: 100vh;
            overflow-y: auto;
            padding: 40px 48px;
            scroll-behavior: smooth;
        }

        /* Brand & Logo */
        .brand {
            display: flex;
            align-items: center;
            gap: 16px;
            margin-bottom: 48px;
            text-decoration: none;
        }

        .brand-logo {
            width: 44px;
            height: 44px;
            background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%);
            border-radius: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #ffffff;
            font-family: var(--font-display);
            font-weight: 800;
            font-size: 24px;
            box-shadow: 0 8px 24px var(--primary-glow);
        }

        .brand-name {
            font-family: var(--font-display);
            font-size: 24px;
            font-weight: 800;
            letter-spacing: -0.75px;
            background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        /* Navigation Menu */
        .nav-menu {
            display: flex;
            flex-direction: column;
            gap: 10px;
            list-style: none;
        }

        .nav-item button {
            width: 100%;
            display: flex;
            align-items: center;
            gap: 14px;
            padding: 16px 20px;
            background: transparent;
            border: none;
            border-radius: var(--inner-radius);
            color: var(--text-secondary);
            font-size: 15px;
            font-weight: 600;
            cursor: pointer;
            text-align: left;
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
        }

        .nav-item.active button,
        .nav-item button:hover {
            color: var(--primary);
            background: var(--primary-glow);
            transform: translateX(6px);
        }

        .nav-item.active button {
            border: 1px solid var(--primary-border);
            box-shadow: 0 4px 12px var(--primary-glow);
        }

        .sidebar-footer {
            margin-top: auto;
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-top: 20px;
            border-top: 1px solid var(--border-color);
        }

        /* Theme Toggle */
        .theme-toggle {
            width: 44px;
            height: 44px;
            border-radius: var(--inner-radius);
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            background: var(--glass-bg);
            border: 1px solid var(--glass-border);
            color: var(--primary);
            font-size: 18px;
            box-shadow: var(--glass-shadow);
            transition: transform 0.2s ease;
        }

        .theme-toggle:hover {
            transform: scale(1.05);
        }

        /* Page Headers */
        .top-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 36px;
        }

        .page-title {
            font-family: var(--font-display);
            font-size: 32px;
            font-weight: 800;
            letter-spacing: -0.5px;
            background: linear-gradient(135deg, var(--text-primary) 30%, var(--text-secondary) 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        /* Metric Cards Grid */
        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 16px;
            margin-bottom: 32px;
        }

        @media (max-width: 900px) {
            .metrics-grid {
                grid-template-columns: repeat(2, 1fr);
            }
        }

        @media (max-width: 480px) {
            .metrics-grid {
                grid-template-columns: 1fr;
            }
        }

        .metric-card {
            padding: 16px 20px;
            position: relative;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            gap: 4px;
        }

        .metric-card.metric-rows { border-left: 4px solid var(--primary); }
        .metric-card.metric-cols { border-left: 4px solid var(--secondary); }
        .metric-card.metric-missing { border-left: 4px solid var(--accent); }
        .metric-card.metric-dups { border-left: 4px solid var(--warning); }

        .metric-label {
            font-size: 11px;
            color: var(--text-muted);
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.75px;
        }

        .metric-value {
            font-family: var(--font-display);
            font-size: 24px;
            font-weight: 800;
            color: var(--text-primary);
        }

        .metric-sub {
            font-size: 11px;
            color: var(--text-secondary);
            font-weight: 500;
        }

        /* Tab Panels animations */
        .tab-panel {
            display: none;
            animation: slideUp 0.4s cubic-bezier(0.16, 1, 0.3, 1) forwards;
        }

        .tab-panel.active {
            display: block;
        }

        @keyframes slideUp {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }

        /* Tables & Lists */
        .table-container {
            overflow-x: auto;
            margin: 16px 0;
            border-radius: var(--inner-radius);
            border: 1px solid var(--border-color);
        }

        table {
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            text-align: left;
        }

        th {
            background: var(--primary-glow);
            color: var(--text-primary);
            font-weight: 700;
            font-size: 14px;
            padding: 18px 24px;
            border-bottom: 1px solid var(--border-color);
        }

        td {
            padding: 16px 24px;
            border-bottom: 1px solid var(--border-color);
            color: var(--text-secondary);
            font-size: 14px;
            font-weight: 500;
        }

        tr:last-child td {
            border-bottom: none;
        }

        tr:hover td {
            background: rgba(99, 102, 241, 0.04);
        }

        /* Cards Layout */
        .dashboard-row {
            display: grid;
            grid-template-columns: 1fr;
            gap: 28px;
            margin-bottom: 28px;
        }

        @media (min-width: 1024px) {
            .dashboard-row.two-cols {
                grid-template-columns: 1fr 1fr;
            }
            .dashboard-row.three-cols {
                grid-template-columns: 1fr 1fr 1fr;
            }
        }

        .card {
            padding: 32px;
            position: relative;
        }

        .card-title {
            font-family: var(--font-display);
            font-size: 20px;
            font-weight: 700;
            margin-bottom: 24px;
            display: flex;
            align-items: center;
            gap: 12px;
            color: var(--text-primary);
        }

        /* Split layout for variables */
        .split-layout {
            display: grid;
            grid-template-columns: 340px 1fr;
            gap: 32px;
            height: calc(100vh - 280px);
            min-height: 500px;
        }

        /* Variable selector panel (Left) */
        .var-selector-panel {
            padding: 24px;
            display: flex;
            flex-direction: column;
            gap: 16px;
            overflow: hidden;
        }

        .search-container {
            position: relative;
            width: 100%;
        }

        .search-bar {
            width: 100%;
            padding: 14px 16px 14px 40px;
            border-radius: var(--inner-radius);
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--border-color);
            color: var(--text-primary);
            font-size: 14px;
            font-weight: 600;
            outline: none;
            transition: all 0.2s ease;
        }

        .search-bar:focus {
            border-color: var(--primary);
            box-shadow: 0 0 0 3px var(--primary-glow);
            background: rgba(255, 255, 255, 0.08);
        }

        .search-icon {
            position: absolute;
            left: 14px;
            top: 50%;
            transform: translateY(-50%);
            color: var(--text-muted);
            font-size: 16px;
            pointer-events: none;
        }

        /* Filters list badges */
        .filter-tabs {
            display: flex;
            gap: 8px;
            overflow-x: auto;
            padding-bottom: 4px;
        }

        .filter-tab {
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 700;
            border: 1px solid var(--border-color);
            background: transparent;
            color: var(--text-secondary);
            cursor: pointer;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            transition: all 0.2s ease;
        }

        .filter-tab.active,
        .filter-tab:hover {
            background: var(--primary-glow);
            border-color: var(--primary);
            color: var(--primary);
        }

        .var-list {
            flex: 1;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 8px;
            padding-right: 4px;
        }

        .var-list-btn {
            width: 100%;
            padding: 14px 18px;
            border-radius: var(--inner-radius);
            border: 1px solid transparent;
            background: transparent;
            cursor: pointer;
            text-align: left;
            display: flex;
            justify-content: space-between;
            align-items: center;
            color: var(--text-secondary);
            font-weight: 600;
            font-size: 14px;
            transition: all 0.2s ease;
        }

        .var-list-btn:hover {
            background: rgba(99, 102, 241, 0.06);
            color: var(--text-primary);
        }

        .var-list-btn.active {
            background: var(--primary-glow);
            border: 1px solid var(--primary-border);
            color: var(--primary);
            box-shadow: 0 4px 12px var(--primary-glow);
        }

        .var-type-badge {
            font-size: 9px;
            padding: 4px 8px;
            border-radius: 20px;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .var-type-badge.numeric {
            background: var(--primary-glow);
            color: var(--primary);
        }

        .var-type-badge.categorical {
            background: var(--secondary-glow);
            color: var(--secondary);
        }

        .var-type-badge.datetime {
            background: var(--warning-glow);
            color: var(--warning);
        }

        /* Variable detail panel (Right) */
        .var-detail-container {
            height: 100%;
            overflow-y: auto;
            padding: 32px;
        }

        .var-detail-panel {
            display: none;
            animation: slideUp 0.3s cubic-bezier(0.16, 1, 0.3, 1) forwards;
        }

        .var-detail-panel.active {
            display: block;
        }

        .var-detail-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 30px;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 20px;
        }

        .var-detail-title {
            font-family: var(--font-display);
            font-size: 26px;
            font-weight: 800;
            display: flex;
            align-items: center;
            gap: 14px;
            color: var(--text-primary);
        }

        .details-grid {
            display: grid;
            grid-template-columns: 1fr;
            gap: 32px;
        }

        @media (min-width: 1200px) {
            .details-grid {
                grid-template-columns: 1fr 1.2fr;
            }
        }

        .stat-group {
            display: flex;
            flex-direction: column;
            gap: 8px;
        }

        .section-subtitle {
            font-size: 12px;
            color: var(--text-muted);
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-top: 16px;
            margin-bottom: 8px;
        }

        .stat-row {
            display: flex;
            justify-content: space-between;
            padding: 12px 0;
            border-bottom: 1px solid var(--border-color);
            font-size: 14px;
        }

        .stat-row:last-child {
            border-bottom: none;
        }

        .stat-name {
            color: var(--text-secondary);
            font-weight: 600;
        }

        .stat-value {
            color: var(--text-primary);
            font-weight: 700;
        }

        /* Plot Styling & Lightbox */
        .plot-container {
            display: flex;
            justify-content: center;
            align-items: center;
            background: #ffffff;
            padding: 24px;
            border-radius: var(--inner-radius);
            border: 1px solid var(--border-color);
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.01);
            position: relative;
            cursor: zoom-in;
            overflow: hidden;
        }

        .plot-container::after {
            content: '🔍 Click to expand';
            position: absolute;
            bottom: 12px;
            right: 12px;
            background: rgba(15, 23, 42, 0.7);
            color: #ffffff;
            font-size: 10px;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 20px;
            opacity: 0;
            transition: opacity 0.2s ease;
        }

        .plot-container:hover::after {
            opacity: 1;
        }

        /* No invert filter on plots to keep original colors */

        .plot-container img {
            max-width: 100%;
            height: auto;
            border-radius: 8px;
            display: block;
        }

        /* Lightbox modal overlay */
        .lightbox-modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(15, 23, 42, 0.9);
            backdrop-filter: blur(12px);
            z-index: 9999;
            justify-content: center;
            align-items: center;
            cursor: zoom-out;
        }

        .lightbox-content {
            max-width: 90%;
            max-height: 90%;
            background: #ffffff;
            padding: 24px;
            border-radius: var(--card-radius);
            position: relative;
        }

        /* Close button styling */
        .close-lightbox {
            position: absolute;
            top: 24px;
            right: 32px;
            color: #ffffff;
            font-size: 48px;
            font-weight: bold;
            cursor: pointer;
            transition: color 0.2s ease, transform 0.2s ease;
            z-index: 10000;
            user-select: none;
        }
        .close-lightbox:hover {
            color: var(--primary);
            transform: scale(1.1);
        }

        .lightbox-content img {
            max-width: 100%;
            max-height: 80vh;
            display: block;
            border-radius: var(--inner-radius);
        }

        /* Quality Insights Cards */
        .insight-card {
            display: flex;
            gap: 16px;
            padding: 20px;
            border-radius: var(--inner-radius);
            margin-bottom: 16px;
            border-left: 5px solid transparent;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.02);
        }

        .insight-card.success {
            background: var(--success-glow);
            border-left-color: var(--success);
        }

        .insight-card.info {
            background: var(--primary-glow);
            border-left-color: var(--primary);
        }

        .insight-card.warning {
            background: var(--warning-glow);
            border-left-color: var(--warning);
        }

        .insight-icon {
            font-size: 22px;
            display: flex;
            align-items: center;
        }

        .insight-message {
            font-size: 14px;
            font-weight: 600;
            color: var(--text-secondary);
            line-height: 1.6;
        }

        /* Timeline for Cleaning Logs */
        .timeline {
            position: relative;
            padding-left: 32px;
            border-left: 2px solid var(--border-color);
            margin-top: 16px;
        }

        .timeline-item {
            position: relative;
            margin-bottom: 24px;
        }

        .timeline-item:last-child {
            margin-bottom: 0;
        }

        .timeline-marker {
            position: absolute;
            left: -41px;
            top: 2px;
            width: 16px;
            height: 16px;
            border-radius: 50%;
            background: var(--primary);
            border: 4px solid var(--glass-bg);
            box-shadow: 0 0 0 3px var(--primary-glow);
        }

        .timeline-content {
            font-family: monospace;
            font-size: 13px;
            color: var(--text-secondary);
            background: var(--glass-bg);
            border: 1px solid var(--border-color);
            padding: 12px 18px;
            border-radius: var(--inner-radius);
        }

        /* Empty states */
        .empty-state {
            text-align: center;
            padding: 60px 40px;
            color: var(--text-muted);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 16px;
        }

        .empty-state h2 {
            font-family: var(--font-display);
            font-weight: 700;
            font-size: 22px;
            color: var(--text-primary);
        }

        .empty-state p {
            font-size: 14px;
            max-width: 420px;
            line-height: 1.5;
        }

        /* Scrollbars customization */
        html, body, * {
            scrollbar-width: thin;
            scrollbar-color: rgba(99, 102, 241, 0.4) transparent;
        }

        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }

        ::-webkit-scrollbar-track {
            background: transparent;
        }

        ::-webkit-scrollbar-thumb {
            background: rgba(99, 102, 241, 0.4);
            border-radius: 10px;
            border: 2px solid transparent;
            background-clip: padding-box;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: rgba(99, 102, 241, 0.75);
            border: 2px solid transparent;
            background-clip: padding-box;
        }

    </style>
</head>
<body>

    <!-- Sidebar Navigation -->
    <div id="sidebar" class="glass-panel">
        <a href="#" class="brand">
            <div class="brand-logo">S</div>
            <div class="brand-name">SagarAnalysis</div>
        </a>
        
        <ul class="nav-menu">
            <li class="nav-item active" data-tab="tab-overview">
                <button>
                    <span>📊</span> Dataset Overview
                </button>
            </li>
            <li class="nav-item" data-tab="tab-variables">
                <button>
                    <span>🔍</span> Variables Profile
                </button>
            </li>
            <li class="nav-item" data-tab="tab-correlations">
                <button>
                    <span>🔗</span> Correlations
                </button>
            </li>
            <li class="nav-item" data-tab="tab-target">
                <button>
                    <span>🎯</span> Target Variable
                </button>
            </li>
            <li class="nav-item" data-tab="tab-insights">
                <button>
                    <span>💡</span> Auto Insights
                </button>
            </li>
        </ul>

        <div class="sidebar-footer">
            <div class="theme-toggle" id="theme-toggle-btn" title="Toggle Light/Dark Theme">
                ☀️
            </div>
            <div style="font-size: 12px; color: var(--text-muted); font-weight: 700;">v0.1.7</div>
        </div>
    </div>

    <!-- Main Content Panel -->
    <div id="main-content">
        
        <!-- Header -->
        <div class="top-bar">
            <h1 class="page-title" id="tab-title">Dataset Overview</h1>
        </div>

        <!-- Metrics Row -->
        <div class="metrics-grid">
            <div class="metric-card glass-panel metric-rows">
                <div class="metric-label">Total Rows</div>
                <div class="metric-value">{{ overview.num_rows }}</div>
                <div class="metric-sub">Dataset records</div>
            </div>
            <div class="metric-card glass-panel metric-cols">
                <div class="metric-label">Total Columns</div>
                <div class="metric-value">{{ overview.num_columns }}</div>
                <div class="metric-sub">Total features count</div>
            </div>
            <div class="metric-card glass-panel metric-missing">
                <div class="metric-label">Missing Cells</div>
                <div class="metric-value">{{ overview.missing_cells }}</div>
                <div class="metric-sub">{{ "%.2f"|format(overview.missing_percentage) }}% null cells ratio</div>
            </div>
            <div class="metric-card glass-panel metric-dups">
                <div class="metric-label">Duplicate Rows</div>
                <div class="metric-value">{{ overview.duplicate_rows }}</div>
                <div class="metric-sub">Identical rows flagged</div>
            </div>
        </div>

        <!-- TAB 1: OVERVIEW -->
        <div id="tab-overview" class="tab-panel active">
            <div class="dashboard-row two-cols">
                <div class="card glass-panel">
                    <h2 class="card-title"><span>📂</span> Metadata Summary</h2>
                    <div class="table-container">
                        <table>
                            <tbody>
                                <tr>
                                    <td>Memory Usage</td>
                                    <td style="font-weight:800; color:var(--text-primary);">{{ "%.2f"|format(overview.memory_usage_bytes / 1024 / 1024) }} MB</td>
                                </tr>
                                <tr>
                                    <td>Target Column Detected</td>
                                    <td style="font-weight:800; color:var(--primary);">{{ overview.target_detected or "None" }}</td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>

                <div class="card glass-panel">
                    <h2 class="card-title"><span>⚙️</span> Column Types</h2>
                    <div class="table-container">
                        <table>
                            <thead>
                                <tr>
                                    <th>Type</th>
                                    <th>Count</th>
                                </tr>
                            </thead>
                            <tbody>
                                {% for dtype, count in overview.dtypes.items() %}
                                <tr>
                                    <td style="font-family:monospace; font-weight:700;">{{ dtype }}</td>
                                    <td style="font-weight:800; color:var(--text-primary);">{{ count }}</td>
                                </tr>
                                {% endfor %}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>

            <!-- Cleaning summary log -->
            {% if cleaning_summary %}
            <div class="card glass-panel" style="margin-top:28px;">
                <h2 class="card-title"><span>🧹</span> Data Cleaning Operations Applied</h2>
                <div class="table-container">
                    <table>
                        <tbody>
                            <tr>
                                <td>Initial Shape</td>
                                <td style="font-weight:800;">{{ cleaning_summary.initial_shape[0] }} rows × {{ cleaning_summary.initial_shape[1] }} columns</td>
                            </tr>
                            <tr>
                                <td>Final Shape</td>
                                <td style="font-weight:800; color:var(--success);">{{ cleaning_summary.final_shape[0] }} rows × {{ cleaning_summary.final_shape[1] }} columns</td>
                            </tr>
                            <tr>
                                <td>Cleaning Execution Time</td>
                                <td style="font-weight:800;">{{ "%.4f"|format(cleaning_summary.execution_time_seconds) }} seconds</td>
                            </tr>
                        </tbody>
                    </table>
                </div>

                <div class="section-subtitle" style="margin-top:24px;">Detailed Operation Sequence</div>
                <div class="timeline">
                    {% for log in cleaning_summary.logs %}
                    <div class="timeline-item">
                        <div class="timeline-marker"></div>
                        <div class="timeline-content">{{ log }}</div>
                    </div>
                    {% endfor %}
                </div>
            </div>
            {% endif %}
        </div>

        <!-- TAB 2: VARIABLES PROFILE -->
        <div id="tab-variables" class="tab-panel">
            <div class="split-layout">
                
                <!-- Variable Selector Side -->
                <div class="glass-panel var-selector-panel">
                    <div class="search-container">
                        <span class="search-icon">🔍</span>
                        <input type="text" class="search-bar" id="var-search" placeholder="Search variables..." oninput="filterVariables()">
                    </div>

                    <div class="filter-tabs">
                        <button class="filter-tab active" onclick="setVariableFilter('all', this)">All</button>
                        <button class="filter-tab" onclick="setVariableFilter('numeric', this)">Numeric</button>
                        <button class="filter-tab" onclick="setVariableFilter('categorical', this)">Categorical</button>
                    </div>

                    <div class="var-list">
                        {% for col_name, col in columns.items() %}
                        <button class="var-list-btn {% if loop.first %}active{% endif %}" data-var="{{ col_name }}" data-type="{{ col.type }}" onclick="selectVariable('{{ col_name }}')">
                            <span style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap; max-width:170px;">{{ col_name }}</span>
                            <span class="var-type-badge {{ col.type }}">{{ col.type }}</span>
                        </button>
                        {% endfor %}
                    </div>
                </div>

                <!-- Variable details profile view (Right) -->
                <div class="glass-panel" style="overflow:hidden;">
                    <div class="var-detail-container">
                        {% for col_name, col in columns.items() %}
                        <div class="var-detail-panel {% if loop.first %}active{% endif %}" id="detail-{{ col_name }}">
                            <div class="var-detail-header">
                                <h2 class="var-detail-title">
                                    <span>📊</span> {{ col_name }}
                                </h2>
                                <span class="var-type-badge {{ col.type }}">{{ col.type }}</span>
                            </div>

                            <div class="details-grid">
                                <div class="stat-group">
                                    <div class="section-subtitle">Properties</div>
                                    <div class="stat-row">
                                        <span class="stat-name">Missing Values</span>
                                        <span class="stat-value" style="color:{% if col.missing_count > 0 %}var(--accent){% else %}inherit{% endif %};">
                                            {{ col.missing_count }} ({{ "%.1f"|format(col.missing_percentage) }}%)
                                        </span>
                                    </div>
                                    <div class="stat-row">
                                        <span class="stat-name">Unique Values</span>
                                        <span class="stat-value">{{ col.unique_count }} ({{ "%.1f"|format(col.unique_percentage) }}%)</span>
                                    </div>

                                    {% if col.type == 'numeric' %}
                                    <div class="section-subtitle">Statistics</div>
                                    <div class="stat-row">
                                        <span class="stat-name">Mean</span>
                                        <span class="stat-value">{{ "%.4f"|format(col.mean) }}</span>
                                    </div>
                                    <div class="stat-row">
                                        <span class="stat-name">Std Deviation</span>
                                        <span class="stat-value">{{ "%.4f"|format(col.std) }}</span>
                                    </div>
                                    <div class="stat-row">
                                        <span class="stat-name">Min</span>
                                        <span class="stat-value">{{ "%.4f"|format(col.min) }}</span>
                                    </div>
                                    <div class="stat-row">
                                        <span class="stat-name">Median (50%)</span>
                                        <span class="stat-value">{{ "%.4f"|format(col.median) }}</span>
                                    </div>
                                    <div class="stat-row">
                                        <span class="stat-name">Max</span>
                                        <span class="stat-value">{{ "%.4f"|format(col.max) }}</span>
                                    </div>
                                    <div class="stat-row">
                                        <span class="stat-name">Skewness</span>
                                        <span class="stat-value">{{ "%.2f"|format(col.skewness) }}</span>
                                    </div>
                                    <div class="stat-row">
                                        <span class="stat-name">Outliers (IQR)</span>
                                        <span class="stat-value" style="color:{% if col.outlier_count > 0 %}var(--accent){% else %}var(--success){% endif %};">
                                            {{ col.outlier_count }} ({{ "%.1f"|format(col.outlier_percentage) }}%)
                                        </span>
                                    </div>
                                    {% endif %}

                                    {% if col.type == 'categorical' %}
                                    <div class="section-subtitle">Most Frequent</div>
                                    <div class="stat-row">
                                        <span class="stat-name">Top Class</span>
                                        <span class="stat-value" style="max-width:180px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">"{{ col.top_value }}"</span>
                                    </div>
                                    <div class="stat-row">
                                        <span class="stat-name">Frequency</span>
                                        <span class="stat-value">{{ col.top_frequency }}</span>
                                    </div>
                                    <div class="stat-row">
                                        <span class="stat-name">Percentage</span>
                                        <span class="stat-value">{{ "%.1f"|format(col.top_percentage) }}%</span>
                                    </div>
                                    {% endif %}

                                    {% if col.type == 'datetime' %}
                                    <div class="section-subtitle">Date Limits</div>
                                    <div class="stat-row">
                                        <span class="stat-name">Earliest</span>
                                        <span class="stat-value">{{ col.min }}</span>
                                    </div>
                                    <div class="stat-row">
                                        <span class="stat-name">Latest</span>
                                        <span class="stat-value">{{ col.max }}</span>
                                    </div>
                                    <div class="stat-row">
                                        <span class="stat-name">Range Span</span>
                                        <span class="stat-value">{{ col.range }}</span>
                                    </div>
                                    {% endif %}
                                </div>

                                <!-- Plot container -->
                                <div>
                                    <div class="section-subtitle">Distribution Visualization</div>
                                    <div class="plot-container" onclick="openLightbox(this)">
                                        {% if plots[col_name] %}
                                        <img src="{{ plots[col_name] }}" alt="Distribution Chart for {{ col_name }}">
                                        {% else %}
                                        <div class="empty-state">No distribution chart generated.</div>
                                        {% endif %}
                                    </div>
                                </div>
                            </div>
                        </div>
                        {% endfor %}
                    </div>
                </div>

            </div>
        </div>

        <!-- TAB 3: CORRELATIONS -->
        <div id="tab-correlations" class="tab-panel">
            <div class="card glass-panel" style="display:flex; flex-direction:column; align-items:center;">
                <h2 class="card-title" style="align-self:flex-start;"><span>🔗</span> Feature Correlations Heatmap</h2>
                {% if plots['correlation'] %}
                <div class="plot-container" style="max-width:850px; width:100%;" onclick="openLightbox(this)">
                    <img src="{{ plots['correlation'] }}" alt="Correlation Heatmap">
                </div>
                {% else %}
                <div class="empty-state">Not enough numerical columns to compute correlations.</div>
                {% endif %}
            </div>
        </div>

        <!-- TAB 4: TARGET VARIABLE -->
        <div id="tab-target" class="tab-panel">
            {% if not overview.target_detected %}
            <div class="card glass-panel empty-state">
                <h2>No Target Variable Specified</h2>
                <p>Specify a target variable during the analysis call to explore associations: `sa.analysis(df, target="your_column")`</p>
            </div>
            {% else %}
            <div class="dashboard-row two-cols">
                <div class="card glass-panel">
                    <h2 class="card-title"><span>🎯</span> Target Profile: "{{ target.name }}"</h2>
                    <div class="table-container">
                        <table>
                            <tbody>
                                <tr>
                                    <td>Variable Name</td>
                                    <td style="font-weight:800; color:var(--primary)">{{ target.name }}</td>
                                </tr>
                                <tr>
                                    <td>Profile Type</td>
                                    <td style="font-weight:800; text-transform:uppercase;">{{ target.type }}</td>
                                </tr>
                            </tbody>
                        </table>
                    </div>

                    {% if target.type == 'categorical' and target.distribution %}
                    <div class="section-subtitle">Class Distribution</div>
                    <div class="table-container">
                        <table>
                            <thead>
                                <tr>
                                    <th>Class Value</th>
                                    <th>Record Count</th>
                                </tr>
                            </thead>
                            <tbody>
                                {% for cls_val, cnt in target.distribution.items() %}
                                <tr>
                                    <td style="font-weight:600;">{{ cls_val }}</td>
                                    <td style="font-weight:800; color:var(--text-primary);">{{ cnt }}</td>
                                </tr>
                                {% endfor %}
                            </tbody>
                        </table>
                    </div>
                    {% endif %}
                </div>

                <div class="card glass-panel">
                    <h2 class="card-title"><span>📈</span> Associations with Features</h2>
                    {% if target.relationships %}
                        {% if target.type == 'numeric' %}
                        <div class="table-container">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Feature</th>
                                        <th>Pearson Coefficient ($r$)</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {% for feat, rel in target.relationships.items() %}
                                    <tr>
                                        <td style="font-weight:600;">{{ feat }}</td>
                                        <td style="font-weight:800; color:{% if rel.correlation|abs > 0.5 %}var(--primary){% else %}inherit{% endif %};">
                                            {{ "%.4f"|format(rel.correlation) }}
                                        </td>
                                    </tr>
                                    {% endfor %}
                                </tbody>
                            </table>
                        </div>
                        {% else %}
                        <div class="table-container">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Feature</th>
                                        <th>Summary Association</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {% for feat, rel in target.relationships.items() %}
                                    <tr>
                                        <td style="font-weight:600;">{{ feat }}</td>
                                        <td>Grouped averages calculated. See relationship chart.</td>
                                    </tr>
                                    {% endfor %}
                                </tbody>
                            </table>
                        </div>
                        {% endif %}
                    {% else %}
                    <div class="empty-state">No other columns available to assess relationships.</div>
                    {% endif %}
                </div>
            </div>

            <!-- Target relationship plots grid -->
            {% if target.relationships %}
            <div class="card glass-panel" style="margin-top:28px;">
                <h2 class="card-title"><span>📊</span> Target Relationship Charts</h2>
                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(350px, 1fr)); gap:24px;">
                    {% for feat in target.relationships.keys() %}
                        {% if plots['target_' ~ feat] %}
                        <div style="display:flex; flex-direction:column; gap:8px;">
                            <h4 style="font-size:13px; font-weight:700; color:var(--text-secondary)">{{ target.name }} vs {{ feat }}</h4>
                            <div class="plot-container" onclick="openLightbox(this)">
                                <img src="{{ plots['target_' ~ feat] }}" alt="Relationship Plot for {{ feat }}">
                            </div>
                        </div>
                        {% endif %}
                    {% endfor %}
                </div>
            </div>
            {% endif %}

            {% endif %}
        </div>

        <!-- TAB 5: AUTO INSIGHTS -->
        <div id="tab-insights" class="tab-panel">
            <div class="card glass-panel">
                <h2 class="card-title"><span>💡</span> Automated Data Quality & Profile Insights</h2>
                
                {% if not insights %}
                <div class="empty-state">No key insights or warnings could be found. The dataset is in standard condition.</div>
                {% else %}
                
                {% for category, items in insights.items() %}
                <div style="margin-bottom:32px;">
                    <h3 style="text-transform:uppercase; font-size:12px; color:var(--text-muted); letter-spacing:1px; margin-bottom:16px; font-weight:800;">
                        {{ category }}
                    </h3>
                    
                    {% for item in items %}
                    <div class="insight-card {{ item.level }}">
                        <div class="insight-icon">
                            {% if item.level == 'success' %}✅
                            {% elif item.level == 'warning' %}⚠️
                            {% else %}ℹ️
                            {% endif %}
                        </div>
                        <div class="insight-message">
                            {{ item.message }}
                        </div>
                    </div>
                    {% endfor %}
                </div>
                {% endfor %}
                
                {% endif %}
            </div>
        </div>

    </div>

    <!-- Lightbox Modal container -->
    <div id="lightbox" class="lightbox-modal" onclick="closeLightbox()">
        <span class="close-lightbox" onclick="closeLightbox()">&times;</span>
        <div class="lightbox-content" onclick="event.stopPropagation()">
            <img id="lightbox-img" src="" alt="Expanded Plot">
        </div>
    </div>

    <!-- Scripting for tabs, theme, selectors, search -->
    <script>
        // Sidebar tab switching logic
        document.querySelectorAll('.nav-item').forEach(item => {
            item.addEventListener('click', () => {
                document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
                document.querySelectorAll('.tab-panel').forEach(panel => panel.classList.remove('active'));

                item.classList.add('active');
                const targetPanelId = item.getAttribute('data-tab');
                document.getElementById(targetPanelId).classList.add('active');

                // Update page title
                const titleText = item.innerText.substring(3);
                document.getElementById('tab-title').innerText = titleText;
            });
        });

        // Theme Toggle logic
        const themeToggleBtn = document.getElementById('theme-toggle-btn');
        themeToggleBtn.addEventListener('click', () => {
            const currentTheme = document.documentElement.getAttribute('data-theme');
            let newTheme = 'light';
            if (currentTheme === 'light') {
                newTheme = 'dark';
                themeToggleBtn.innerText = '☀️';
            } else {
                newTheme = 'light';
                themeToggleBtn.innerText = '🌙';
            }
            document.documentElement.setAttribute('data-theme', newTheme);
        });

        // Variable Detail Selector logic
        function selectVariable(colName) {
            document.querySelectorAll('.var-list-btn').forEach(btn => btn.classList.remove('active'));
            document.querySelectorAll('.var-detail-panel').forEach(panel => panel.classList.remove('active'));
            
            const activeBtn = document.querySelector(`.var-list-btn[data-var="${colName}"]`);
            if (activeBtn) activeBtn.classList.add('active');
            
            const activePanel = document.getElementById(`detail-${colName}`);
            if (activePanel) activePanel.classList.add('active');
        }

        // Variable search filter logic
        let currentFilterType = 'all';
        
        function filterVariables() {
            const query = document.getElementById('var-search').value.toLowerCase();
            document.querySelectorAll('.var-list-btn').forEach(btn => {
                const varName = btn.getAttribute('data-var').toLowerCase();
                const varType = btn.getAttribute('data-type').toLowerCase();
                
                const matchesSearch = varName.includes(query);
                const matchesFilter = (currentFilterType === 'all') || (varType === currentFilterType);
                
                if (matchesSearch && matchesFilter) {
                    btn.style.display = 'flex';
                } else {
                    btn.style.display = 'none';
                }
            });
        }

        function setVariableFilter(type, element) {
            currentFilterType = type;
            document.querySelectorAll('.filter-tab').forEach(tab => tab.classList.remove('active'));
            element.classList.add('active');
            filterVariables();

            // Auto-select first visible variable
            const visibleButtons = Array.from(document.querySelectorAll('.var-list-btn')).filter(btn => btn.style.display !== 'none');
            if (visibleButtons.length > 0) {
                selectVariable(visibleButtons[0].getAttribute('data-var'));
            }
        }

        // Lightbox Zoom Modal logic
        function openLightbox(element) {
            const imgElement = element.querySelector('img');
            if (imgElement && imgElement.src) {
                const lightbox = document.getElementById('lightbox');
                const lightboxImg = document.getElementById('lightbox-img');
                lightboxImg.src = imgElement.src;
                lightbox.style.display = 'flex';
            }
        }

        function closeLightbox() {
            document.getElementById('lightbox').style.display = 'none';
        }
    </script>
</body>
</html>
"""
