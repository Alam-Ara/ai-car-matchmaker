import mysql.connector
from datetime import datetime
import json
import os
import sys

def search_cars(intent: str, budget: int, car_type: str = None, target_date: str = None) -> list:
    """
    Search for cars in the database based on intent, budget, body style, and availability date.
    
    Args:
        intent (str): 'rent' or 'buy'
        budget (int): Maximum budget (monthly for rent, total price for buy)
        car_type (str, optional): 'SUV', 'Sedan', 'Coupe', or 'Convertible'. Defaults to None.
        target_date (str, optional): Target date by which the car must be available (YYYY-MM-DD). Defaults to None.
    """
    try:
        conn = mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password="1234",
            database="car_matchmaker"
        )
        cursor = conn.cursor(dictionary=True)
        
        query = "SELECT * FROM car_listings WHERE intent = %s AND price <= %s"
        params = [intent, budget]
        
        if car_type and car_type.lower() != 'any' and car_type.lower() != 'none' and car_type != '':
            query += " AND type = %s"
            params.append(car_type)
            
        if target_date and target_date.lower() != 'none' and target_date != '':
            query += " AND availability_date <= %s"
            params.append(target_date)
            
        query += " ORDER BY price DESC"
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        # Convert date to string format for JSON serialization
        for car in results:
            if 'availability_date' in car and car['availability_date']:
                car['availability_date'] = car['availability_date'].strftime('%Y-%m-%d')
                
        return results
    except Exception as e:
        print(f"Error in search_cars: {e}", file=sys.stderr)
        return []

# MCP server wrapper
try:
    from mcp.server.fastmcp import FastMCP
    mcp = FastMCP("BMW Car Matchmaker Tool Server")

    @mcp.tool()
    def search_cars_tool(intent: str, budget: int, car_type: str = None, target_date: str = None) -> str:
        """
        Search mock car database for matches.
        
        Args:
            intent: Either 'rent' or 'buy'
            budget: Max price limit (total price for buy, monthly rate for rent)
            car_type: Body style like 'SUV', 'Sedan', 'Coupe', or 'Convertible'
            target_date: Target availability date in 'YYYY-MM-DD' format
        """
        results = search_cars(intent, budget, car_type, target_date)
        return json.dumps(results, indent=2)

except ImportError:
    # If mcp is not installed yet (during setup/testing)
    mcp = None
    pass

if __name__ == "__main__":
    # If run directly as a script, we can run the tool server or do a test search
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        # Test query
        test_results = search_cars("buy", 70000, "SUV", "2026-09-01")
        print("Test Search Results:")
        print(json.dumps(test_results, indent=2))
    elif mcp:
        # Run MCP server
        mcp.run()
    else:
        print("MCP SDK not installed. Run 'pip install mcp' to use the MCP server.")
