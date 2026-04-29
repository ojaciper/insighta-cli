# Insighta CLI

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![CLI](https://img.shields.io/badge/CLI-Insighta-orange.svg)](https://github.com/yourusername/insighta-cli)

A powerful command-line interface for the Insighta Labs+ demographic intelligence platform. Query, analyze, and manage demographic data directly from your terminal.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Commands Reference](#commands-reference)
- [Authentication](#authentication)
- [Profile Management](#profile-management)
- [Natural Language Search](#natural-language-search)
- [Export & Reporting](#export--reporting)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Development](#development)
- [License](#license)

## 🎯 Overview

Insighta CLI provides a terminal-based interface to the Insighta Labs+ demographic intelligence platform. It allows data analysts, researchers, and developers to query demographic data, perform natural language searches, and export reports without leaving the command line.

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔐 **Secure Authentication** | GitHub OAuth with PKCE, secure token storage |
| 👥 **Profile Management** | List, filter, sort, and paginate through profiles |
| 🔍 **Natural Language Search** | Query using plain English |
| 📊 **CSV Export** | Export filtered data to CSV files |
| 🎨 **Rich Output** | Beautiful tables and formatted output |
| 🔄 **Auto Token Refresh** | Seamless token management |
| 👑 **Role-Based Access** | Admin and analyst permissions |

## 📦 Installation

### Prerequisites

- Python 3.9 or higher
- pip package manager

### Method 1: Install from Source (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/insighta-cli.git
cd insighta-cli

# Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install the CLI
pip install -e .