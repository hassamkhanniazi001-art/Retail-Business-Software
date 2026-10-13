# Khan Mart — Retail Business Analysis System

A terminal-based retail management application built with Python. The project models core retail operations—customers, suppliers, products, inventory, purchases, and sales—while exploring object-oriented design, layered architecture, validation, CSV persistence, and automated testing.

> **Project scope:** This is a learning-focused Python application. The current user interface is a command-line menu; it is not a web application or a production point-of-sale system.

## What the application does

- **Manages customers and suppliers:** collects stakeholder details and assigns generated IDs.
- **Processes purchases:** records purchases from suppliers, supports purchasing existing products and introducing new products, and updates inventory information.
- **Processes sales:** validates the customer and requested products, checks stock availability, records sale items, and adjusts inventory quantities.
- **Applies business rules:** checks supported payment methods, IDs, quantities, prices, and inventory settings through validation logic and custom exceptions.
- **Persists data with CSV files:** loads the existing data at startup and saves the application's data when the user exits normally.
- **Provides combined data views:** uses pandas to assemble stakeholder, product/inventory, transaction, and transaction-item data for inspection and analysis.
- **Includes automated tests:** unit and integration tests cover stakeholder management and important purchase/sale workflows.

## Architecture and design

The code is organized by responsibility so that terminal interaction, business workflows, data management, and lower-level operations do not all live in one file.

```text
main.py
   │  Command-line interface and user input
   ▼
management.py — Company
   │  Application-level facade and composition root
   ├── domains/   Coordinates business workflows
   ├── services/  Manages individual retail resources
   ├── core/      Provides foundational data-management classes
   └── utils/     Shared types, input helpers, standards, exceptions

Data files ───── domains/data_management.py ───── pandas DataFrames
Tests ────────── tests/unit/ and tests/integration/
```

### Main components

| Component | Responsibility |
|---|---|
| `main.py` | Displays the menu, collects input, invokes application operations, and reports common application errors. |
| `management.py` | Defines `Company`, the application-level facade. It creates and connects services and domain coordinators and exposes the main operations to the CLI. |
| `core/` | Contains reusable foundations for primary data modules, stakeholders, transactions, and transaction items. These classes centralize shared data-handling and validation behavior. |
| `services/` | Contains managers for customers, suppliers, products, inventory, purchases, sales, and purchase/sale line items. |
| `domains/` | Coordinates higher-level product, purchase, sale, and data-loading/persistence workflows. |
| `utils/` | Holds shared type definitions, input helpers, payment-method standards, and application-specific exceptions. |
| `tests/unit/` | Contains unit-level tests for application operations. |
| `tests/integration/` | Contains tests for interactions across purchase, sale, inventory, and related managers. |
| `tests/testdata/` | Holds separate CSV fixtures for tests, including data used to represent valid and invalid cases. |
| `data/` | Holds the application's normal CSV data files. |

### Design approach

- **Composition:** `Company` constructs and connects the required managers and domain objects rather than relying on multiple inheritance to combine the whole application.
- **Separation of responsibilities:** the CLI handles interaction, domain classes coordinate workflows, and services manage specific resources.
- **Shared foundations:** core classes provide common behavior for related data types.
- **Centralized validation:** reusable checks and custom exceptions help report invalid IDs, quantities, ages, prices, payment methods, and inventory settings.
- **CSV persistence:** pandas DataFrames are used for in-memory data handling, while CSV files provide simple local persistence.

## Technology stack

- **Python** — application logic and object-oriented structure
- **pandas** — tabular data management and CSV input/output
- **dateparser** — parsing date/time values in transaction-related code
- **NumPy** — used by the test suite for a data-type assertion
- **pytest** — automated unit and integration tests

Python 3.12 is recommended because it matches the version used during development.

## Getting started

### 1. Get the project

Download and extract the ZIP, or clone the repository if you have its GitHub URL. Open a terminal in the project root—the directory containing `main.py` and `management.py`.

### 2. Create and activate a virtual environment

**Windows PowerShell:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```bat
py -m venv .venv
.venv\Scripts\activate.bat
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Run the application

```bash
python main.py
```

The menu currently provides these options:

1. Add a customer
2. Add a supplier
3. Make a purchase
4. Make a sale
5. Exit

Follow the prompts. The application loads its existing data at startup and saves data when you exit through the menu.

## Running the tests

From the project root, run:

```bash
python -m pytest -q
```

The test suite includes stakeholder-related unit tests and purchase/sale integration tests. Test fixtures are kept in `tests/testdata/` so that test data can be managed separately from the application's normal data files.

## Data files and persistence

The application uses four CSV files in `data/`:

| File | Purpose |
|---|---|
| `products.csv` | Product information and inventory fields, including prices, quantity, capacity, and reorder level. |
| `stake_holders.csv` | Customer and supplier records, distinguished by stakeholder type. |
| `transactions.csv` | Purchase and sale transaction records. |
| `items.csv` | Individual line items associated with purchase or sale transactions. |

`domains/data_management.py` loads these files, normalizes column/value whitespace, distributes the data to the relevant managers, and constructs combined views. The application saves its combined data back to CSV when `Company.save_data()` is called; the CLI calls it when the user exits normally.

**Important:** Run the program from the project root so the relative data paths resolve correctly. Keep a backup of the CSV files before manually editing them or testing changes that modify persistent data.

## Current validation rules

The current code includes checks such as:

- Customer and supplier age must meet the configured minimum age.
- IDs supplied to operations must refer to known records.
- Quantities and prices must satisfy the relevant validation rules.
- A product's selling price must be greater than its purchase price.
- Inventory capacity must be greater than the configured reorder level.
- Sales must not request more stock than is available.
- Payment methods must match one of the configured values: `Cash`, `Jazz cash`, or `Easy paisa`.

The exact rules are defined in the relevant service/core classes and `utils/standards.py`.

## Current scope and possible next steps

The present version focuses on a reliable command-line foundation and the separation of retail workflows into distinct modules. Natural future extensions include stronger reporting and analytics, broader update/search functions in the user interface, more comprehensive edge-case tests, improved configuration, and an API or graphical interface.

These are possible extensions rather than features of the current command-line version.

## Notes

- This project is intended for learning and demonstration; review and test the code before using it with real business records.
- Do not place real customer identity details or other sensitive information in a public repository.
