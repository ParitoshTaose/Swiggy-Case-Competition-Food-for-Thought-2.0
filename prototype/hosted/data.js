// Generated from prototype/data.json and saved Swiggy MCP results (restaurant names, areas, ratings, menu prices only).
const SEED = {
 "simulated": true,
 "note": "Rates, availability and capacity are illustrative figures from the TechFest presentation. Restaurant names are used for demonstration only.",
 "event": {
  "simulated": true,
  "society": "Demo Student Society",
  "title": "TechFest",
  "venue": "Main Lawn",
  "time": "16:30",
  "heads": 65,
  "veg": 40,
  "budget": 180
 },
 "rules": {
  "simulated": true,
  "buffer_pct": 10,
  "cutoff_hours": 24,
  "range_km": 3,
  "food_gst_pct": 5,
  "delivery_fee": 250,
  "delivery_gst_pct": 18
 },
 "kitchens": [
  {
   "simulated": true,
   "id": "dabba",
   "name": "Dabba Garam",
   "menu": "Vegetarian and non-vegetarian meals",
   "kind": "Event catering",
   "bulk_price": 165,
   "capacity": 120,
   "notice_hours": 0,
   "slot_start": "15:00",
   "slot_end": "18:00",
   "veg": true,
   "nonveg": true,
   "distance_km": 0.9,
   "reliability": "new"
  },
  {
   "simulated": true,
   "id": "box8",
   "name": "Box8",
   "menu": "Vegetarian and non-vegetarian meals",
   "kind": "Event catering",
   "bulk_price": 170,
   "capacity": 80,
   "notice_hours": 0,
   "slot_start": "15:00",
   "slot_end": "18:00",
   "veg": true,
   "nonveg": true,
   "distance_km": 2.8,
   "reliability": "new"
  },
  {
   "simulated": true,
   "id": "nbc",
   "name": "Nothing But Chicken",
   "menu": "Vegetarian and non-vegetarian meals",
   "kind": "Event catering",
   "bulk_price": 185,
   "capacity": 60,
   "notice_hours": 0,
   "slot_start": "15:00",
   "slot_end": "18:00",
   "veg": true,
   "nonveg": true,
   "distance_km": 2.1,
   "reliability": "new"
  }
 ],
 "approval": {
  "simulated": true,
  "approver": "Prof. R. Mehta · Faculty Coordinator"
 },
 "timeline": [
  {
   "simulated": true,
   "time": "13:30",
   "text": "Kitchen confirms the order"
  },
  {
   "simulated": true,
   "time": "14:30",
   "text": "In preparation"
  },
  {
   "simulated": true,
   "time": "15:45",
   "text": "Meals packed and counted"
  },
  {
   "simulated": true,
   "time": "16:00",
   "text": "Out for delivery"
  },
  {
   "simulated": true,
   "time": "16:25",
   "text": "Delivered at Main Lawn"
  }
 ],
 "invoice": {
  "simulated": true,
  "number": "PREVIEW-001",
  "billed_to": "Demo College (simulated)",
  "reference": "TechFest • Student Society",
  "issuer": "Illustrative supplier"
 }
};
const MCP_SAVED = {
 "source": "saved",
 "restaurants": [
  {
   "name": "ITC Aashirvaad Soul Creations",
   "area": "Santacruz",
   "km": 2.6,
   "rating": 4.2,
   "cost": "₹500 for two",
   "status": "OPEN"
  },
  {
   "name": "Sarvodaya Pure Veg",
   "area": "Andheri East",
   "km": 3.6,
   "rating": 4.2,
   "cost": "₹350 for two",
   "status": "OPEN"
  },
  {
   "name": "Homely and Healthy Appetite",
   "area": "Santacruz East",
   "km": 4.5,
   "rating": 4.5,
   "cost": "₹400 for two",
   "status": "OPEN"
  },
  {
   "name": "Haldiram's Restaurant",
   "area": "Juhu",
   "km": 1.9,
   "rating": 4,
   "cost": "₹400 for two",
   "status": "OPEN"
  },
  {
   "name": "BOX8 - Desi Meals",
   "area": "Juhu",
   "km": 1.3,
   "rating": 4.7,
   "cost": "₹200 for two",
   "status": "OPEN"
  },
  {
   "name": "Mom's Dabba-Homestyle Meals",
   "area": "NEW LINK ROAD",
   "km": 3,
   "rating": 3.8,
   "cost": "₹300 for two",
   "status": "OPEN"
  }
 ],
 "when": "21 Dec 2026, 16:21",
 "menus": [
  {
   "name": "Dabba Garam (Homestyle,Combo, Thali & More)",
   "when": "21 Dec 2026, 16:21",
   "items": [
    {
     "name": "Dal Makhni Paratha Meal",
     "price": 125,
     "veg": true
    },
    {
     "name": "Dal Khichdi [450ml]",
     "price": 169,
     "veg": true
    },
    {
     "name": "Dal Khichdi Tadka [450ml]",
     "price": 179,
     "veg": true
    }
   ]
  },
  {
   "name": "BOX8 - Desi Meals",
   "when": "21 Dec 2026, 16:21",
   "items": [
    {
     "name": "South Indian Curd-Rice Meal",
     "price": 229,
     "veg": true
    },
    {
     "name": "Ghee Dal Khichdi Meal",
     "price": 229,
     "veg": true
    },
    {
     "name": "Ghee Toor Dal Khichdi Thali",
     "price": 229,
     "veg": true
    },
    {
     "name": "Ghee Millet Khichdi Meal [High Protein]",
     "price": 229,
     "veg": true
    }
   ]
  },
  {
   "name": "Nothing But Chicken",
   "when": "21 Dec 2026, 16:22",
   "items": [
    {
     "name": "Chicken Shawarma Roll",
     "price": 159,
     "veg": false
    },
    {
     "name": "Boneless Chicken Dum Biryani",
     "price": 360,
     "veg": false
    }
   ]
  }
 ]
};
