
# GridSense

GridSense is a physics-based solar monitoring and anomaly detection system developed as part of INFO 4190 at Kwantlen Polytechnic University.

## Project Overview

The purpose of GridSense is to monitor solar inverter performance, identify abnormal readings and classify alerts into three categories:

- Equipment fault
- Suspected cyberattack
- Benign environmental change

## Current Features

- Plant overview and monitoring of 24 inverters
- Alert filtering and detailed explanations
- Measured and expected performance graphs
- Alert acknowledgement and assignment
- Investigation notes and confirmed cause
- Alert closure
- CSV report export
- User role selection
- System configuration
- User management
- Test Mode interface

## Repository Structure

- frontend/ - React dashboard and user interface
- backend/ - FastAPI and database integration
- detection/ - Physics checks and detection algorithms
- tests/ - System testing
- docs/ - Project documentation

## Running the Frontend

Requirements: Node.js and npm.

Run the following commands from the repository folder:

    cd frontend
    npm ci
    npm run dev

Open the localhost link displayed in the terminal.

## Live Website

https://gridsenseapp.netlify.app

## Current Development Status

The frontend currently runs independently using sample JSON data. Backend integration, database connectivity, authentication and role-based access restrictions will be implemented during INFO 4290.

## Technologies

- React
- Chart.js
- JavaScript
- Vite
- Python (planned system integration)
- FastAPI (planned)
- PostgreSQL (planned)
- Git and GitHub

## Development Workflow

Team members will work on separate branches and submit pull requests before merging changes into the main branch.

Passwords, API keys and raw datasets should not be uploaded to the repository.
