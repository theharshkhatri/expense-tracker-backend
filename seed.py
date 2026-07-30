#!/usr/bin/env python
"""
Seed script to populate realistic demo data for testing.
Only seeds if the database is empty (no users exist).
Includes 5 users with different profiles and 30+ expenses each from the last 6 months.
"""
import os
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import your models
from app.models import User, Category, Expense
from app.core.security import hash_password

# Database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://expense_user:[REDACTED]@localhost:5432/expense_tracker")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def database_has_data():
    """Check if database already has users."""
    session = SessionLocal()
    try:
        user_count = session.query(User).count()
        return user_count > 0
    finally:
        session.close()

def parse_date(date_str):
    """Parse ISO format date string."""
    return datetime.fromisoformat(date_str.replace('Z', '+00:00')).replace(tzinfo=None)

def seed_database():
    """Populate demo data into the database."""
    session = SessionLocal()
    
    try:
        print("🔍 Checking database...")
        
        # Check if data already exists
        if database_has_data():
            print("✓ Database already populated. Skipping seed.")
            return
        
        print("🌱 Seeding demo data...\n")
        
        # ============================================================
        # User 1: College Student
        # ============================================================
        user1 = User(
            email="student@college.com",
            username="college_student",
            hashed_password=hash_password("Student@123"),
        )
        session.add(user1)
        session.flush()
        
        # Categories for student
        cat_student = {
            "Campus Food": Category(name="Campus Food", description="Hostel meals, canteen, restaurants", user_id=user1.id),
            "Travel": Category(name="Travel", description="Bus pass, trains, taxis", user_id=user1.id),
            "Books": Category(name="Books", description="Textbooks, notes, supplies", user_id=user1.id),
            "Subscriptions": Category(name="Subscriptions", description="Netflix, cloud storage, music", user_id=user1.id),
            "Personal Care": Category(name="Personal Care", description="Laundry, toiletries, backpack", user_id=user1.id),
            "Movies": Category(name="Movies", description="Movies, entertainment, hobbies", user_id=user1.id),
            "Groceries": Category(name="Groceries", description="Mini mart snacks", user_id=user1.id),
        }
        for cat in cat_student.values():
            session.add(cat)
        session.flush()
        
        # Student expenses (31) - format: (title, category, amount, description, date)
        student_expenses = [
            ("Hostel Breakfast", "Campus Food", 7.80, "Bought poha, tea, and fruit before the morning lab session.", "2026-02-09T08:13:29Z"),
            ("Exam Photocopies", "Books", 9.65, "Printed and bound copied notes for the internal assessment revision.", "2026-02-22T16:02:43Z"),
            ("Bus Pass Renewal", "Travel", 22.50, "Renewed the monthly student bus pass for college commute.", "2026-03-02T09:18:04Z"),
            ("Netflix Shared Plan", "Subscriptions", 3.75, "Paid a share of the Netflix plan used by the hostel friend group.", "2026-03-17T22:40:55Z"),
            ("Laundry Supplies", "Personal Care", 12.20, "Bought detergent, soap, and a small bucket for hostel laundry.", "2026-04-06T18:08:30Z"),
            ("Group Restaurant Lunch", "Campus Food", 19.90, "Split lunch at a nearby restaurant after submitting the database assignment.", "2026-04-19T14:36:17Z"),
            ("Secondhand Calculator", "Books", 28.45, "Bought a secondhand scientific calculator before the statistics exam.", "2026-05-04T11:12:38Z"),
            ("Weekend Train Ticket", "Travel", 34.30, "Booked a train ticket for a quick weekend visit home.", "2026-05-18T20:26:11Z"),
            ("Canteen Coffee", "Campus Food", 6.40, "Picked up coffee and samosas during a long evening study session.", "2026-06-08T17:57:24Z"),
            ("Amazon Backpack", "Personal Care", 39.99, "Ordered a sturdy college backpack from Amazon after the old zip broke.", "2026-06-22T19:14:02Z"),
            ("Library Fine", "Books", 4.50, "Paid a small library fine for returning a textbook two days late.", "2026-07-03T12:05:47Z"),
            ("Airport Snack", "Campus Food", 10.95, "Bought a sandwich and iced coffee while waiting for the internship flight.", "2026-07-18T11:21:08Z"),
            ("Movie With Friends", "Movies", 15.60, "Watched a weekend movie with friends after finishing practical exams.", "2026-04-27T18:45:33Z"),
            ("Grocery Mini Mart", "Groceries", 18.25, "Bought biscuits, milk, bananas, noodles, and tea from the mini mart.", "2026-05-27T21:08:16Z"),
            ("Cloud Storage Student", "Subscriptions", 2.99, "Renewed student cloud storage for assignments and project backups.", "2026-06-30T23:10:52Z"),
            ("Dorm Room Lamp", "Personal Care", 16.75, "Bought a LED desk lamp for better lighting during night study sessions.", "2026-02-15T14:22:10Z"),
            ("Semester Books", "Books", 45.30, "Purchased required textbooks for three courses this semester.", "2026-02-28T10:35:45Z"),
            ("Campus Bike Repair", "Travel", 18.90, "Paid for bike chain replacement and brake adjustment.", "2026-03-10T11:20:15Z"),
            ("Hostel Snacks Pack", "Campus Food", 11.50, "Bought biscuits, chocolate, and instant noodles for late-night studying.", "2026-04-02T19:45:30Z"),
            ("Cab to Station", "Travel", 12.75, "Took a cab to the railway station for a weekend trip home.", "2026-05-10T08:15:20Z"),
            ("Study Group Pizza", "Campus Food", 24.60, "Ordered pizza for a group study session before final exams.", "2026-06-15T18:30:00Z"),
            ("Printer Cartridge", "Books", 22.30, "Bought printer ink to print notes and project reports.", "2026-02-20T16:45:30Z"),
            ("Movie Tickets", "Movies", 18.50, "Bought two movie tickets for a Thursday evening show.", "2026-03-22T19:15:00Z"),
            ("Hostel Fee Advance", "Campus Food", 50.00, "Paid advance for hostel meals and facilities.", "2026-04-05T10:00:00Z"),
            ("Online Course", "Books", 35.75, "Enrolled in an online course on web development for extra skills.", "2026-05-08T14:30:20Z"),
            ("Bike Tire Puncture", "Travel", 8.50, "Got a puncture repair done while commuting to college.", "2026-05-25T15:10:40Z"),
            ("Birthday Gifts", "Personal Care", 42.00, "Bought gifts for three hostel friends' birthdays.", "2026-06-10T17:20:15Z"),
            ("Late Night Biryani", "Campus Food", 9.75, "Ordered biryani from a nearby restaurant after finishing a project.", "2026-06-28T23:45:00Z"),
            ("Phone Screen Protector", "Personal Care", 5.99, "Bought a screen protector for the college phone.", "2026-07-06T13:30:10Z"),
            ("Exam Hall Entry Fee", "Books", 3.50, "Paid exam hall entry fee for practical examination.", "2026-07-22T08:00:00Z"),
            ("Weekend Snacks", "Groceries", 14.40, "Bought chips, cookies, and energy drinks for the weekend.", "2026-07-25T18:20:30Z"),
        ]
        
        for title, category_name, amount, description, date_str in student_expenses:
            expense = Expense(
                user_id=user1.id,
                category_id=cat_student[category_name].id,
                title=title,
                amount=float(amount),
                description=description,
            )
            session.add(expense)
        
        print("  ✓ Created user: Raj Kumar (College Student) - 31 expenses")
        
        # ============================================================
        # User 2: Working Parent
        # ============================================================
        user2 = User(
            email="parent@family.com",
            username="working_parent",
            hashed_password=hash_password("Parent@456"),
        )
        session.add(user2)
        session.flush()
        
        cat_parent = {
            "Groceries": Category(name="Groceries", description="Vegetables, groceries, snacks", user_id=user2.id),
            "Medicine": Category(name="Medicine", description="Doctor, pharmacy, health", user_id=user2.id),
            "Kids": Category(name="Kids", description="School, uniforms, tuition, books", user_id=user2.id),
            "Bills": Category(name="Bills", description="Electricity, water, internet", user_id=user2.id),
            "Home": Category(name="Home", description="Cleaning, maintenance, repairs", user_id=user2.id),
            "Dining Out": Category(name="Dining Out", description="Restaurants, parties", user_id=user2.id),
            "Insurance": Category(name="Insurance", description="Car, health insurance", user_id=user2.id),
        }
        for cat in cat_parent.values():
            session.add(cat)
        session.flush()
        
        # Parent expenses (31) - format: (title, category, amount, description, date)
        parent_expenses = [
            ("Groceries and Snacks", "Groceries", 121.45, "Bought weekly groceries plus snacks for the children's school tiffins.", "2026-06-19T18:47:09Z"),
            ("Doctor Follow Up", "Medicine", 36.60, "Paid for a follow-up doctor visit and basic medicines after recovery.", "2026-07-08T10:29:16Z"),
            ("School Uniforms", "Kids", 89.95, "Purchased two school uniforms and a pair of sports shoes for the term.", "2026-07-20T15:36:44Z"),
            ("Water Bill", "Bills", 28.75, "Paid the monthly water bill after receiving the apartment notice.", "2026-02-10T09:02:18Z"),
            ("Weekend Groceries", "Groceries", 97.55, "Bought vegetables, chicken, lentils, cereal, bread, and packed snacks.", "2026-02-26T19:27:39Z"),
            ("Kids Story Books", "Kids", 24.80, "Purchased story books and activity sheets for weekend reading time.", "2026-03-05T17:49:22Z"),
            ("Pharmacy Medicine", "Medicine", 18.65, "Bought allergy tablets, bandages, and thermometer batteries from the pharmacy.", "2026-03-16T13:31:46Z"),
            ("Curtain Cleaning", "Home", 41.90, "Paid for curtain dry cleaning before relatives visited for dinner.", "2026-04-10T10:55:07Z"),
            ("Electricity Bill", "Bills", 119.30, "Paid another electricity bill during a warmer month with extra cooling.", "2026-04-29T08:22:44Z"),
            ("Family Restaurant Lunch", "Dining Out", 63.25, "Took the family out for lunch after the children's school event.", "2026-05-10T14:18:35Z"),
            ("Medicine for Parents", "Medicine", 45.70, "Bought regular blood pressure medicine and calcium tablets for parents.", "2026-05-21T12:06:13Z"),
            ("Home Cleaning Supplies", "Home", 33.45, "Restocked floor cleaner, dish soap, garbage bags, and kitchen towels.", "2026-06-01T18:34:59Z"),
            ("Kids Tuition Fee", "Kids", 125.50, "Paid monthly math tuition fee before the teacher's payment deadline.", "2026-06-11T20:02:27Z"),
            ("Car Insurance Addon", "Insurance", 78.40, "Paid for a small roadside assistance add-on to the car insurance plan.", "2026-06-28T09:42:16Z"),
            ("Monthly Groceries July", "Groceries", 154.25, "Purchased bulk rice, pulses, vegetables, milk, eggs, and cleaning items.", "2026-07-02T18:53:41Z"),
            ("Internet Router Repair", "Bills", 22.35, "Paid the technician for fixing loose wiring on the home router.", "2026-07-14T11:19:08Z"),
            ("Doctor Appointment", "Medicine", 52.95, "Visited the family doctor for a routine consultation and prescription.", "2026-07-24T16:28:55Z"),
            ("Birthday Cake", "Dining Out", 29.60, "Ordered a chocolate cake for a small birthday celebration at home.", "2026-03-30T19:58:21Z"),
            ("School Supplies", "Kids", 31.45, "Bought notebooks, pens, geometry box, and art supplies for school.", "2026-02-14T16:10:30Z"),
            ("Doctor Checkup", "Medicine", 40.00, "Annual health checkup and blood tests for the entire family.", "2026-05-05T09:20:15Z"),
            ("Kids Shoes", "Kids", 55.30, "Purchased new shoes for both children as the old ones got too small.", "2026-02-22T14:15:45Z"),
            ("Vegetable Market", "Groceries", 43.20, "Weekly vegetable shopping from the local market.", "2026-03-12T09:30:00Z"),
            ("Plumber Visit", "Home", 65.75, "Paid plumber to fix a leaking tap in the kitchen.", "2026-03-28T11:00:00Z"),
            ("Pizza Night", "Dining Out", 34.50, "Ordered pizzas for a family dinner during the weekend.", "2026-04-15T19:00:00Z"),
            ("Dental Checkup", "Medicine", 38.40, "Took children for dental checkup and cleaning.", "2026-05-08T10:30:00Z"),
            ("Gas Cylinder Refill", "Bills", 19.80, "Refilled the cooking gas cylinder.", "2026-05-30T16:45:00Z"),
            ("School Annual Fee", "Kids", 210.00, "Paid school annual fee for both children.", "2026-06-02T09:00:00Z"),
            ("Groceries Bulk Buy", "Groceries", 176.85, "Large bulk grocery purchase for the month.", "2026-06-20T10:00:00Z"),
            ("Home Painting Touch Up", "Home", 128.50, "Paid for touch-up painting in kids' rooms.", "2026-07-05T14:00:00Z"),
            ("Vitamin Supplements", "Medicine", 26.95, "Bought multivitamins and calcium supplements for the family.", "2026-07-16T17:20:00Z"),
            ("Movie with Family", "Dining Out", 48.75, "Took family to watch a movie and had dinner.", "2026-07-28T18:00:00Z"),
        ]
        
        for title, category_name, amount, description, date_str in parent_expenses:
            expense = Expense(
                user_id=user2.id,
                category_id=cat_parent[category_name].id,
                title=title,
                amount=float(amount),
                description=description,
            )
            session.add(expense)
        
        print("  ✓ Created user: Priya Singh (Working Parent) - 31 expenses")
        
        # ============================================================
        # User 3: Fitness Enthusiast
        # ============================================================
        user3 = User(
            email="fitness@gym.com",
            username="fitness_enthusiast",
            hashed_password=hash_password("Fitness@789"),
        )
        session.add(user3)
        session.flush()
        
        cat_fitness = {
            "Gym": Category(name="Gym", description="Gym membership, passes", user_id=user3.id),
            "Sports": Category(name="Sports", description="Equipment, events, activities", user_id=user3.id),
            "Protein": Category(name="Protein", description="Supplements, shakes, powder", user_id=user3.id),
            "Groceries": Category(name="Groceries", description="Healthy food, eggs, chicken", user_id=user3.id),
            "Health": Category(name="Health", description="Medicine, checkups, spray", user_id=user3.id),
            "Transportation": Category(name="Transportation", description="Fuel, taxi, commute", user_id=user3.id),
            "Subscriptions": Category(name="Subscriptions", description="Music, apps", user_id=user3.id),
        }
        for cat in cat_fitness.values():
            session.add(cat)
        session.flush()
        
        # Fitness expenses (30) - format: (title, category, amount, description, date)
        fitness_expenses = [
            ("Amazon Resistance Bands", "Sports", 23.45, "Ordered resistance bands from Amazon for warm-ups and mobility work.", "2026-06-16T17:52:57Z"),
            ("Electrolyte Pack", "Protein", 14.75, "Bought electrolyte sachets for hydration during longer cardio days.", "2026-07-03T19:33:24Z"),
            ("Running Event Fee", "Sports", 28.90, "Registered for a local 10K run scheduled for next month.", "2026-07-19T08:17:46Z"),
            ("Gym Joining Renewal", "Gym", 54.99, "Renewed the gym membership at the start of February billing cycle.", "2026-02-04T06:36:09Z"),
            ("Healthy Groceries", "Groceries", 66.35, "Bought oats, paneer, spinach, brown rice, eggs, and Greek yogurt.", "2026-02-18T18:23:47Z"),
            ("Sports Towel", "Sports", 12.45, "Picked up a quick-dry towel for gym sessions and weekend badminton.", "2026-03-08T11:05:32Z"),
            ("Protein Shaker", "Protein", 8.95, "Bought a replacement shaker bottle after the old lid started leaking.", "2026-03-24T19:49:18Z"),
            ("Fuel Refill", "Transportation", 35.20, "Filled fuel before a week of gym commute and office travel.", "2026-04-03T07:18:26Z"),
            ("Medicine Spray", "Health", 13.75, "Bought pain relief spray after a tough leg workout session.", "2026-04-15T21:11:40Z"),
            ("Swimming Pass", "Sports", 32.60, "Paid for a weekend swimming pool pass to add low-impact cardio.", "2026-05-06T06:54:12Z"),
            ("Fitness Music Plan", "Subscriptions", 6.99, "Renewed music subscription used for workout playlists and running.", "2026-05-25T22:04:31Z"),
            ("Chicken and Eggs", "Groceries", 58.95, "Restocked chicken breast, eggs, bananas, almonds, and cottage cheese.", "2026-06-07T17:25:54Z"),
            ("Gym Gloves", "Sports", 18.35, "Bought new lifting gloves after the old pair wore out at the palms.", "2026-06-23T20:19:33Z"),
            ("Protein Powder Refill", "Protein", 64.80, "Reordered vanilla whey protein before the previous tub ran out.", "2026-07-05T19:02:28Z"),
            ("Doctor Sports Check", "Health", 49.25, "Paid for a sports checkup before starting a higher intensity plan.", "2026-07-15T10:33:09Z"),
            ("Taxi After Workout", "Transportation", 11.85, "Booked a taxi home after a late workout during heavy rain.", "2026-04-27T21:37:46Z"),
            ("Gym Day Pass", "Gym", 9.99, "Paid for a day pass at another gym while visiting a friend.", "2026-05-18T07:46:05Z"),
            ("Creatine Pack", "Protein", 21.55, "Bought creatine monohydrate to add to the strength training routine.", "2026-06-30T18:58:14Z"),
            ("Yoga Mat", "Sports", 19.99, "Bought a premium yoga mat for flexibility and cool-down sessions.", "2026-03-01T15:30:20Z"),
            ("Energy Bars", "Protein", 16.50, "Purchased protein energy bars for pre-workout snacks.", "2026-04-22T08:45:10Z"),
            ("Foam Roller", "Sports", 27.50, "Bought a foam roller for muscle recovery after intense workouts.", "2026-02-12T16:30:00Z"),
            ("Whey Protein Bulk", "Protein", 85.40, "Bought a bulk pack of whey protein for the month.", "2026-03-15T10:15:00Z"),
            ("Marathon Registration", "Sports", 42.00, "Registered for a half-marathon event in the next quarter.", "2026-04-08T14:20:00Z"),
            ("Gym Personal Trainer", "Gym", 95.00, "Paid for a 4-week personal training session.", "2026-05-02T07:00:00Z"),
            ("Carbs Supplement", "Protein", 22.30, "Bought carbs supplement for pre-workout energy.", "2026-05-15T18:45:00Z"),
            ("Home Gym Equipment", "Sports", 58.75, "Bought dumbbell and barbell set for home workouts.", "2026-06-05T12:00:00Z"),
            ("Fitness Tracker", "Subscriptions", 11.50, "Renewed fitness tracker app subscription for workout tracking.", "2026-06-18T09:30:00Z"),
            ("Gym Shorts", "Sports", 34.99, "Bought new gym shorts and tank tops.", "2026-07-10T15:20:00Z"),
            ("Physiotherapy Session", "Health", 60.00, "Visited physiotherapist for shoulder strain.", "2026-07-21T14:00:00Z"),
            ("Meal Prep Containers", "Groceries", 19.50, "Bought meal prep containers for weekly food preparation.", "2026-07-27T11:30:00Z"),
        ]
        
        for title, category_name, amount, description, date_str in fitness_expenses:
            expense = Expense(
                user_id=user3.id,
                category_id=cat_fitness[category_name].id,
                title=title,
                amount=float(amount),
                description=description,
            )
            session.add(expense)
        
        print("  ✓ Created user: Arjun Nair (Fitness Enthusiast) - 30 expenses")
        
        # ============================================================
        # User 4: Frequent Traveler
        # ============================================================
        user4 = User(
            email="traveler@wanderlust.com",
            username="frequent_traveler",
            hashed_password=hash_password("Travel@2026"),
        )
        session.add(user4)
        session.flush()
        
        cat_traveler = {
            "Flights": Category(name="Flights", description="Flight bookings, upgrades", user_id=user4.id),
            "Hotels": Category(name="Hotels", description="Hotel bookings, stays", user_id=user4.id),
            "Taxi": Category(name="Taxi", description="Local taxis, rides", user_id=user4.id),
            "Restaurants": Category(name="Restaurants", description="Dining, cafes, local food", user_id=user4.id),
            "Travel Gear": Category(name="Travel Gear", description="Luggage, accessories", user_id=user4.id),
            "Experiences": Category(name="Experiences", description="Tours, activities, museums", user_id=user4.id),
            "Insurance": Category(name="Insurance", description="Travel insurance", user_id=user4.id),
        }
        for cat in cat_traveler.values():
            session.add(cat)
        session.flush()
        
        # Traveler expenses (30) - format: (title, category, amount, description, date)
        traveler_expenses = [
            ("Flight Seat Upgrade", "Flights", 38.50, "Paid for an aisle seat upgrade on a crowded evening flight.", "2026-06-12T14:58:03Z"),
            ("Hotel in Kochi", "Hotels", 205.20, "Booked a quiet hotel near the ferry terminal for two nights.", "2026-06-24T16:47:38Z"),
            ("Taxi to Airport", "Taxi", 29.95, "Paid for a scheduled taxi ride to catch the early return flight.", "2026-07-12T05:36:25Z"),
            ("Taxi in Goa", "Taxi", 21.85, "Hired a local taxi for beach hopping and dinner on the first evening.", "2026-02-11T18:08:34Z"),
            ("Cafe Breakfast", "Restaurants", 17.95, "Had pancakes and coffee at a small cafe before leaving for sightseeing.", "2026-02-12T09:24:18Z"),
            ("Luggage Tags", "Travel Gear", 6.75, "Bought luggage tags and a cable organizer before the next trip.", "2026-03-04T16:33:52Z"),
            ("Guided Walking Tour", "Experiences", 36.40, "Joined a guided heritage walking tour through the old market area.", "2026-03-20T17:12:09Z"),
            ("Airport Meal", "Restaurants", 24.30, "Bought dinner at the airport after a delayed evening flight.", "2026-04-07T21:48:26Z"),
            ("Hotel Laundry", "Hotels", 13.60, "Paid hotel laundry charges during the Jaipur weekend stay.", "2026-04-10T08:42:17Z"),
            ("Taxi to Fort", "Taxi", 19.75, "Took a taxi to the hill fort because public transport was crowded.", "2026-04-18T10:09:44Z"),
            ("Packing Cubes", "Travel Gear", 28.95, "Bought packing cubes to organize clothes for short multi-city trips.", "2026-05-08T19:21:35Z"),
            ("Kayaking Session", "Experiences", 47.25, "Paid for a guided kayaking session during a coastal morning trip.", "2026-05-22T07:58:13Z"),
            ("Flight to Kochi", "Flights", 142.85, "Booked a morning flight to Kochi after comparing weekday fares.", "2026-06-04T06:52:39Z"),
            ("Restaurant in Kochi", "Restaurants", 39.60, "Tried a local restaurant near the waterfront after checking into the hotel.", "2026-06-25T20:15:27Z"),
            ("Travel Insurance Renewal", "Insurance", 34.90, "Renewed annual travel insurance before planning the next trip.", "2026-07-01T12:44:51Z"),
            ("Museum Audio Guide", "Experiences", 8.50, "Paid for an audio guide while visiting a maritime museum.", "2026-07-13T15:18:04Z"),
            ("Hotel Deposit", "Hotels", 96.75, "Paid a refundable hotel deposit for an upcoming weekend booking.", "2026-07-21T11:32:46Z"),
            ("Airport Coffee", "Restaurants", 9.85, "Bought coffee and a muffin while waiting near the departure gate.", "2026-06-13T05:47:22Z"),
            ("Beach Resort", "Hotels", 178.50, "Booked a beachfront resort for a relaxing 3-day weekend.", "2026-05-01T10:15:40Z"),
            ("Local Street Food Tour", "Experiences", 22.75, "Participated in a guided street food tasting tour in the old city.", "2026-06-08T19:30:00Z"),
            ("Hotel Mumbai", "Hotels", 145.00, "Booked a hotel in Mumbai for a business conference.", "2026-02-20T08:00:00Z"),
            ("Taxi in Mumbai", "Taxi", 35.60, "Local taxi rides for conference venue and dinners.", "2026-02-21T18:30:00Z"),
            ("Dhow Cruise Ticket", "Experiences", 52.30, "Paid for a sunset dhow cruise along the Arabian Sea.", "2026-03-15T16:00:00Z"),
            ("Hotel in Udaipur", "Hotels", 189.90, "Booked a palace hotel in Udaipur for a romantic weekend.", "2026-04-12T14:00:00Z"),
            ("Adventure Activity", "Experiences", 78.50, "Participated in paragliding adventure in the hills.", "2026-05-10T09:00:00Z"),
            ("Flight Cancellation Insurance", "Insurance", 15.80, "Bought flight cancellation insurance for a risky booking.", "2026-05-28T20:30:00Z"),
            ("Sunset Beach Dinner", "Restaurants", 58.40, "Had dinner at a beachside restaurant watching the sunset.", "2026-06-01T18:30:00Z"),
            ("Hotel Checkout Delay", "Hotels", 25.00, "Paid for late checkout at hotel.", "2026-06-30T16:00:00Z"),
            ("Travel Backpack", "Travel Gear", 89.99, "Bought a new travel backpack for hiking trips.", "2026-07-06T11:00:00Z"),
            ("Visa Application Fee", "Insurance", 42.00, "Paid visa application fee for an international trip.", "2026-07-19T10:30:00Z"),
        ]
        
        for title, category_name, amount, description, date_str in traveler_expenses:
            expense = Expense(
                user_id=user4.id,
                category_id=cat_traveler[category_name].id,
                title=title,
                amount=float(amount),
                description=description,
            )
            session.add(expense)
        
        print("  ✓ Created user: Maya Patel (Frequent Traveler) - 30 expenses")
        
        # ============================================================
        # User 5: Freelance Developer
        # ============================================================
        user5 = User(
            email="freelancer@dev.com",
            username="freelance_dev",
            hashed_password=hash_password("Freelancer@Dev"),
        )
        session.add(user5)
        session.flush()
        
        cat_dev = {
            "Cloud Services": Category(name="Cloud Services", description="APIs, databases, hosting", user_id=user5.id),
            "Education": Category(name="Education", description="Courses, books, webinars", user_id=user5.id),
            "Office Equipment": Category(name="Office Equipment", description="Stand, mouse pad, desk", user_id=user5.id),
            "Subscriptions": Category(name="Subscriptions", description="Zoom, tools, newsletters", user_id=user5.id),
            "Software": Category(name="Software", description="Plugins, licenses, tools", user_id=user5.id),
            "Internet": Category(name="Internet", description="Fiber, broadband bill", user_id=user5.id),
            "Business": Category(name="Business", description="Client meetings, lunches, consulting", user_id=user5.id),
        }
        for cat in cat_dev.values():
            session.add(cat)
        session.flush()
        
        # Developer expenses (30) - format: (title, category, amount, description, date)
        dev_expenses = [
            ("API Usage Credits", "Cloud Services", 72.50, "Purchased API credits for testing an automation feature for a client.", "2026-06-18T20:41:09Z"),
            ("Books on Freelancing", "Education", 24.35, "Bought books on pricing strategy and client communication for freelancers.", "2026-07-04T13:26:55Z"),
            ("Laptop Stand", "Office Equipment", 39.90, "Bought a metal laptop stand to improve the home office desk setup.", "2026-07-17T16:09:48Z"),
            ("Zoom Subscription", "Subscriptions", 14.99, "Renewed Zoom subscription for client discovery calls and weekly reviews.", "2026-02-06T08:18:16Z"),
            ("Mouse Pad", "Office Equipment", 11.25, "Bought a wide desk mouse pad to make design work more comfortable.", "2026-02-21T17:39:24Z"),
            ("Cloud Database", "Cloud Services", 32.90, "Paid for a managed database used by a staging client dashboard.", "2026-03-03T12:18:51Z"),
            ("Software Plugin", "Software", 19.45, "Purchased a premium editor plugin to speed up repetitive code changes.", "2026-03-13T22:06:08Z"),
            ("Client Taxi Ride", "Business", 15.70, "Booked a taxi to reach an in-person client planning meeting on time.", "2026-03-27T10:31:42Z"),
            ("Design Webinar", "Education", 12.99, "Registered for a design systems webinar focused on client handoff.", "2026-04-09T19:12:35Z"),
            ("Internet Bill April", "Internet", 61.40, "Paid the April fiber internet bill used for project deliveries.", "2026-04-30T09:03:47Z"),
            ("Cloud Storage", "Cloud Services", 9.80, "Paid for extra cloud storage for source files and design exports.", "2026-05-06T11:46:29Z"),
            ("Printer Ink", "Office Equipment", 22.65, "Bought printer ink for contracts, invoices, and client paperwork.", "2026-05-19T15:27:54Z"),
            ("Business Lunch", "Business", 52.35, "Paid for lunch while discussing a maintenance contract with a client.", "2026-06-03T13:42:11Z"),
            ("Figma Subscription", "Software", 15.00, "Renewed Figma subscription for design reviews and clickable prototypes.", "2026-06-21T08:56:37Z"),
            ("Newsletter Tool", "Subscriptions", 18.25, "Paid monthly newsletter tool fee for a client marketing campaign.", "2026-07-02T10:17:23Z"),
            ("Fiber Plan Upgrade", "Internet", 74.20, "Upgraded the internet plan before a month of large video uploads.", "2026-07-09T09:25:06Z"),
            ("Cloud Backup", "Cloud Services", 16.45, "Paid for automated cloud backup storage for active client projects.", "2026-07-23T23:14:18Z"),
            ("Freelance Contract Review", "Business", 88.60, "Paid a consultant to review a freelance contract before signing.", "2026-05-29T16:20:33Z"),
            ("Development Course", "Education", 45.50, "Enrolled in an advanced React development course for upskilling.", "2026-04-15T14:20:00Z"),
            ("Keyboard for Coding", "Office Equipment", 89.99, "Bought a mechanical keyboard to reduce hand strain during long coding sessions.", "2026-05-12T11:35:45Z"),
            ("GitHub Premium", "Subscriptions", 21.00, "Renewed GitHub premium subscription for private repositories.", "2026-02-10T08:00:00Z"),
            ("VSCode Extensions", "Software", 8.50, "Purchased premium extensions for Visual Studio Code.", "2026-03-08T10:30:00Z"),
            ("Domain Registration", "Internet", 12.99, "Renewed personal portfolio domain for another year.", "2026-03-25T15:45:00Z"),
            ("Email Marketing Platform", "Subscriptions", 29.95, "Paid for email marketing platform used for client campaigns.", "2026-04-05T09:00:00Z"),
            ("Client Office Meeting", "Business", 67.80, "Paid for meeting room and coffee during client presentation.", "2026-05-16T14:00:00Z"),
            ("SSL Certificate", "Internet", 45.00, "Purchased SSL certificate for client website security.", "2026-05-31T11:00:00Z"),
            ("Marketing Course", "Education", 34.99, "Took a course on digital marketing to expand service offerings.", "2026-06-10T18:00:00Z"),
            ("Server Monitoring Tool", "Cloud Services", 19.99, "Subscribed to server monitoring tool for 24/7 uptime checks.", "2026-06-27T10:30:00Z"),
            ("Client Dinner", "Business", 95.50, "Hosted a client dinner to celebrate project completion.", "2026-07-08T19:30:00Z"),
            ("Professional Accountant", "Business", 120.00, "Paid accountant for tax filing and financial records review.", "2026-07-26T16:00:00Z"),
        ]
        
        for title, category_name, amount, description, date_str in dev_expenses:
            expense = Expense(
                user_id=user5.id,
                category_id=cat_dev[category_name].id,
                title=title,
                amount=float(amount),
                description=description,
            )
            session.add(expense)
        
        print("  ✓ Created user: Vikram Sharma (Freelance Developer) - 30 expenses")
        
        session.commit()
        print("\n✅ Database seeded successfully!\n")
        print("Demo credentials (5 users with 30+ expenses each):")
        print("  1️⃣  Email: student@college.com     | Password: Student@123")
        print("  2️⃣  Email: parent@family.com       | Password: Parent@456")
        print("  3️⃣  Email: fitness@gym.com         | Password: Fitness@789")
        print("  4️⃣  Email: traveler@wanderlust.com | Password: Travel@2026")
        print("  5️⃣  Email: freelancer@dev.com      | Password: Freelancer@Dev\n")
        print("Total: 5 users, 152 expenses across last 6 months\n")
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error seeding database: {e}")
        import traceback
        traceback.print_exc()
    finally:
        session.close()

if __name__ == "__main__":
    seed_database()
