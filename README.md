# Dodgers Food Promotion Dashboard (needs updating for the 2027 season) (waiting for deals to update)(shows old stats)

## Project Overview (current until lockout)

The Dodgers Food Promotion Dashboard is an automated application that retrieves Los Angeles Dodgers game statistics from the MLB Stats API and determines eligibility for promotional food offers based on game performance. (and other teams in the LA County region)

The project combines sports data collection, data processing, conditional logic, and dashboard development to provide users with a centralized location for tracking Dodgers-related food promotions without manually reviewing game statistics.

The application is designed to run on a Raspberry Pi, providing a lightweight and dedicated dashboard for displaying game results and promotional offers.

## Project Objectives

- Automate the retrieval of Los Angeles Dodgers game statistics.
- Extract and process relevant information from an external API.
- Evaluate game statistics against predefined promotional requirements.
- Present information through a simple and accessible dashboard.
- Reduce the need for manually tracking game results and promotional offers.
- Explore the practical application of sports data and automation.

## Features

- Automated game data retrieval through the MLB Stats API.
- Los Angeles Dodgers game result tracking.
- Home and away game identification.
- Team strikeout tracking.
- Win and loss detection.
- Rule-based promotion eligibility evaluation.
- Dynamic HTML dashboard generation.
- Lightweight Raspberry Pi deployment.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data extraction, processing, and automation |
| MLB Stats API | Baseball statistics and game information |
| JSON | Processing structured API responses |
| HTML | Dashboard structure |
| CSS | Dashboard styling |
| Raspberry Pi | Dedicated dashboard deployment |
| Chromium | Dashboard display in kiosk mode |
| Git and GitHub | Version control and source code management |

## System Architecture

The application follows a lightweight Extract, Transform, and Load (ETL) workflow.

**1. Extract**

Retrieve Los Angeles Dodgers game information from the MLB Stats API.

**2. Transform**

Extract and process relevant game statistics, including game results, team strikeouts, and game location.

**3. Evaluate**

Compare processed statistics against predefined promotional requirements to determine promotion eligibility.

**4. Output**

Generate an HTML dashboard containing game information and promotional offers.

**5. Display**

Present the generated dashboard through a web browser or a dedicated Raspberry Pi display.

## Promotion Eligibility

The application evaluates game statistics against hardcoded promotional rules.

| Promotion | Eligibility Requirement |
|---|---|
| Jack in the Box — Jumbo Jack Promotion | Dodgers record at least seven strikeouts |
| Panda Express — Panda Plate Promotion | Dodgers win a home game |

Promotional requirements are subject to change by participating businesses. The application uses predefined rules and does not automatically retrieve or verify current promotional terms.

## Project Structure

- `update_dashboard.py` — Retrieves game data, processes statistics, evaluates promotions, and generates the dashboard.
- `dashboard.html` — Displays game information and promotional offers.
- `static/styles.css` — Defines the dashboard's visual appearance.
- `README.md` — Provides project documentation.

## Installation

### Prerequisites

- Python 3
- Git
- Internet connection
- Web browser
- Raspberry Pi (optional)

### Getting Started

1. Clone the repository using `git clone` followed by the repository URL.
2. Navigate to the project directory.
3. Run `python update_dashboard.py` to retrieve game information and generate the dashboard.
4. Open `dashboard.html` in a web browser.

The dashboard can be viewed locally without requiring a dedicated web server.

## Raspberry Pi Deployment

The application can be deployed on a Raspberry Pi as a dedicated dashboard using Chromium's kiosk mode.

This provides a lightweight display solution without requiring cloud infrastructure or a dedicated application server.

The Python script can also be scheduled to execute periodically to refresh the dashboard with updated game information.

## Data Source

The application retrieves baseball data from the MLB Stats API.

- API: https://statsapi.mlb.com
- Los Angeles Dodgers Team ID: 119
- Data format: JSON

The project uses publicly accessible baseball statistics to evaluate predefined promotional requirements.

## Technical Skills Demonstrated

- REST API integration
- Data extraction and transformation
- Structured JSON data processing
- Rule-based decision-making
- Python programming
- Sports data analysis
- Process automation
- Dashboard development
- Linux deployment
- Version control

## Current Limitations

- Promotional requirements are hardcoded and require manual updates.
- Data availability depends on the MLB Stats API.
- The application focuses on the Los Angeles Dodgers.
- Historical promotional information is not currently stored in a dedicated database.
- Promotional availability may depend on expiration dates, participating locations, and additional purchase requirements.

## Future Improvements

- Implement automated data quality and validation checks.
- Add unit tests for promotion eligibility logic.
- Improve error handling and logging.
- Integrate a SQL database to store historical game statistics.
- Track historical promotion activation frequency.
- Support additional MLB teams and promotional offers.
- Implement configurable promotion requirements.
- Improve automated dashboard refresh and deployment.
- Develop additional baseball analytics and data visualizations.

## Disclaimer

This is an independent personal project developed for educational purposes. It is not affiliated with, endorsed by, or sponsored by Major League Baseball, the Los Angeles Dodgers, Jack in the Box, or Panda Express.


Developed as a personal project to explore sports analytics, data engineering, automation, and software development.
