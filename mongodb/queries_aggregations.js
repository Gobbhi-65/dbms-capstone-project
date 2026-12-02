// ============================================================================
// Online Food Ordering System - MongoDB Queries, Updates, Aggregations & Index Benchmark
// Database: food_ordering_nosql | Collection: menu_details
// ============================================================================

const dbConn = db.getSiblingDB("food_ordering_nosql");

print("=== 1. DROP CUSTOM INDEXES (BASELINE BEFORE INDEXING) ===");
dbConn.menu_details.dropIndexes();

print("\n=== 2. FIND QUERY: Vegan & Gluten-Free Dishes (No Nuts/Dairy) ===");
const veganSafe = dbConn.menu_details.find(
  {
    dietary_tags: { $all: ["vegan", "gluten-free"] },
    allergens: { $nin: ["nuts", "dairy"] }
  },
  { _id: 0, food_item_id: 1, restaurant_name: 1, item_name: 1, spice_level: 1, "nutrition.calories": 1 }
).limit(6).toArray();
printjson(veganSafe);

print("\n=== 3. FIND QUERY: Spicy High-Protein Dishes (Calories <= 700) ===");
const spicyProtein = dbConn.menu_details.find(
  {
    dietary_tags: "high-protein",
    spice_level: { $in: ["hot", "extra-hot"] },
    "nutrition.calories": { $lte: 700 }
  },
  { _id: 0, food_item_id: 1, restaurant_name: 1, item_name: 1, spice_level: 1, "nutrition.calories": 1, "nutrition.protein_g": 1 }
).limit(6).toArray();
printjson(spicyProtein);

print("\n=== 4. UPDATEONE: Add Seasonal Chef Note & Reduced Prep Time for Dish #1 ===");
const updRes = dbConn.menu_details.updateOne(
  { food_item_id: 1 },
  {
    $set: {
      avg_prep_time_mins: 24,
      seasonal_badge: "Winter Chef Favorite 2026"
    },
    $addToSet: { dietary_tags: "chef-curated" }
  }
);
printjson(updRes);
printjson(dbConn.menu_details.findOne(
  { food_item_id: 1 },
  { _id: 0, food_item_id: 1, item_name: 1, avg_prep_time_mins: 1, seasonal_badge: 1, dietary_tags: 1 }
));

print("\n=== 5. AGGREGATE PIPELINE A: Avg Calories, Avg Protein & Chef Specials per Top Restaurant ===");
const aggRest = dbConn.menu_details.aggregate([
  {
    $group: {
      _id: { restaurant_id: "$restaurant_id", restaurant_name: "$restaurant_name", cuisine: "$cuisine_type" },
      menu_items: { $sum: 1 },
      avg_calories: { $avg: "$nutrition.calories" },
      avg_protein_g: { $avg: "$nutrition.protein_g" },
      chef_specials: { $sum: { $cond: ["$is_chef_special", 1, 0] } }
    }
  },
  { $sort: { "_id.restaurant_id": 1 } },
  { $limit: 8 },
  {
    $project: {
      _id: 0,
      restaurant_id: "$_id.restaurant_id",
      restaurant_name: "$_id.restaurant_name",
      cuisine: "$_id.cuisine",
      menu_items: 1,
      avg_calories: { $round: ["$avg_calories", 1] },
      avg_protein_g: { $round: ["$avg_protein_g", 1] },
      chef_specials: 1
    }
  }
]).toArray();
printjson(aggRest);

print("\n=== 6. AGGREGATE PIPELINE B: Top Dietary Tags Across Platform ===");
const aggTags = dbConn.menu_details.aggregate([
  { $unwind: "$dietary_tags" },
  { $group: { _id: "$dietary_tags", dish_count: { $sum: 1 }, avg_cal: { $avg: "$nutrition.calories" } } },
  { $sort: { dish_count: -1 } },
  { $project: { _id: 0, dietary_tag: "$_id", dish_count: 1, avg_calories: { $round: ["$avg_cal", 1] } } }
]).toArray();
printjson(aggTags);

print("\n=== 7. MONGODB EXPLAIN BENCHMARK: BEFORE INDEXING (COLLSCAN) ===");
const expBefore1 = dbConn.menu_details.find({ food_item_id: 2450 }).explain("executionStats");
const expBefore2 = dbConn.menu_details.find({ restaurant_id: 3, "nutrition.calories": { $lte: 550 } }).explain("executionStats");
const expBefore3 = dbConn.menu_details.find({ dietary_tags: "keto", spice_level: "hot" }).explain("executionStats");

print("M1 (Lookup by food_item_id) BEFORE:", JSON.stringify({
  stage: expBefore1.executionStats.executionStages.stage,
  docsExamined: expBefore1.executionStats.totalDocsExamined,
  keysExamined: expBefore1.executionStats.totalKeysExamined,
  nReturned: expBefore1.executionStats.nReturned,
  execTimeMs: expBefore1.executionStats.executionTimeMillis
}));
print("M2 (Restaurant + Calories <= 550) BEFORE:", JSON.stringify({
  stage: expBefore2.executionStats.executionStages.stage,
  docsExamined: expBefore2.executionStats.totalDocsExamined,
  keysExamined: expBefore2.executionStats.totalKeysExamined,
  nReturned: expBefore2.executionStats.nReturned,
  execTimeMs: expBefore2.executionStats.executionTimeMillis
}));
print("M3 (Dietary Tag + Spice Level) BEFORE:", JSON.stringify({
  stage: expBefore3.executionStats.executionStages.stage,
  docsExamined: expBefore3.executionStats.totalDocsExamined,
  keysExamined: expBefore3.executionStats.totalKeysExamined,
  nReturned: expBefore3.executionStats.nReturned,
  execTimeMs: expBefore3.executionStats.executionTimeMillis
}));

print("\n=== 8. CREATING MONGODB INDEXES ===");
dbConn.menu_details.createIndex({ food_item_id: 1 }, { unique: true, name: "idx_food_item_id_uniq" });
dbConn.menu_details.createIndex({ restaurant_id: 1, "nutrition.calories": 1 }, { name: "idx_rest_calories" });
dbConn.menu_details.createIndex({ dietary_tags: 1, spice_level: 1 }, { name: "idx_dietary_spice" });
dbConn.menu_details.createIndex({ allergens: 1 }, { name: "idx_allergens" });
printjson(dbConn.menu_details.getIndexes());

print("\n=== 9. MONGODB EXPLAIN BENCHMARK: AFTER INDEXING (IXSCAN) ===");
const expAfter1 = dbConn.menu_details.find({ food_item_id: 2450 }).explain("executionStats");
const expAfter2 = dbConn.menu_details.find({ restaurant_id: 3, "nutrition.calories": { $lte: 550 } }).explain("executionStats");
const expAfter3 = dbConn.menu_details.find({ dietary_tags: "keto", spice_level: "hot" }).explain("executionStats");

print("M1 (Lookup by food_item_id) AFTER:", JSON.stringify({
  stage: expAfter1.executionStats.executionStages.inputStage ? expAfter1.executionStats.executionStages.inputStage.stage : expAfter1.executionStats.executionStages.stage,
  docsExamined: expAfter1.executionStats.totalDocsExamined,
  keysExamined: expAfter1.executionStats.totalKeysExamined,
  nReturned: expAfter1.executionStats.nReturned,
  execTimeMs: expAfter1.executionStats.executionTimeMillis
}));
print("M2 (Restaurant + Calories <= 550) AFTER:", JSON.stringify({
  stage: expAfter2.executionStats.executionStages.inputStage ? expAfter2.executionStats.executionStages.inputStage.stage : expAfter2.executionStats.executionStages.stage,
  docsExamined: expAfter2.executionStats.totalDocsExamined,
  keysExamined: expAfter2.executionStats.totalKeysExamined,
  nReturned: expAfter2.executionStats.nReturned,
  execTimeMs: expAfter2.executionStats.executionTimeMillis
}));
print("M3 (Dietary Tag + Spice Level) AFTER:", JSON.stringify({
  stage: expAfter3.executionStats.executionStages.inputStage ? expAfter3.executionStats.executionStages.inputStage.stage : expAfter3.executionStats.executionStages.stage,
  docsExamined: expAfter3.executionStats.totalDocsExamined,
  keysExamined: expAfter3.executionStats.totalKeysExamined,
  nReturned: expAfter3.executionStats.nReturned,
  execTimeMs: expAfter3.executionStats.executionTimeMillis
}));
