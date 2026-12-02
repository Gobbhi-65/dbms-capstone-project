// ============================================================================
// Online Food Ordering System - MongoDB Seed Script (mongosh)
// Database: food_ordering_nosql | Collection: menu_details
// Demonstrates: drop(), insertMany(), countDocuments(), findOne()
// ============================================================================

const fs = require("fs");
const path = require("path");

const dbConn = db.getSiblingDB("food_ordering_nosql");
dbConn.menu_details.drop();

const jsonPath = path.resolve(__dirname, "menu_details.json");
const docs = JSON.parse(fs.readFileSync(jsonPath, "utf8"));

const batchSize = 500;
let inserted = 0;
for (let i = 0; i < docs.length; i += batchSize) {
  const batch = docs.slice(i, i + batchSize);
  const res = dbConn.menu_details.insertMany(batch);
  inserted += Object.keys(res.insertedIds).length;
}

print("Inserted documents into food_ordering_nosql.menu_details:", inserted);
print("Verified total countDocuments():", dbConn.menu_details.countDocuments());
print("\nSample rich semi-structured document (food_item_id = 1):");
printjson(dbConn.menu_details.findOne({ food_item_id: 1 }, { _id: 0 }));
