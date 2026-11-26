# AI Car Matchmaker

A multistep AI agent built for the **Amulate Hackathon — BMW Challenge**. It interviews users through a dynamic Generative UI to learn their preferences, queries vehicle listings using an MCP-compliant search tool, and guides them through a ranked shortlist and mock booking checkout.

## Features
- **4-Slot Conversational Interview**: Collects `intent` (rent/buy), `budget`, `car_type`, and `target_date` one question at a time.
- **Protocol-Based Tool Access (MCP)**: Exposes `search_cars` in `search_tool.py` to query MySQL once all 4 slots are filled.
- **Generative UI Frontend**: React (`frontend/`) dynamically renders widgets (`intent_selector`, `budget_slider`, `car_type_selector`, `checkout_form`, `payment_checkout` with live card preview, and `booking_confirmation` receipt) from agent-emitted JSON.
- **Database & Bookings**: MySQL `car_matchmaker` database seeded with 100 vehicle listings across 10 brands and 10 categories, plus a `bookings` table for checkout persistence.

## Tech Stack
- **Agent & MCP Tool**: Python (`agent.py`, `search_tool.py`, `seed_marketplace.py`)
- **API Gateway**: Java Spring Boot (`gateway/`)
- **Frontend**: React + Vite (`frontend/`)
- **Database**: MySQL

## Running Locally

1. **Seed the MySQL database**
   ```bash
   py seed_marketplace.py
   ```

2. **Start the Spring Boot gateway** (Port `8080`)
   ```bash
   cd gateway
   ./mvnw spring-boot:run
   ```

3. **Start the React frontend** (Port `5173`)
   ```bash
   cd frontend
   npm run dev
   ```

4. Open `http://localhost:5173` in your browser.
