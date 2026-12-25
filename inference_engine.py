import re

# Clean IF-THEN Rules extracted from DATA SET PADDY CARE.xlsx (sheet: RULES (2))
RULES = [
    {
        "rule_id": "R001",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf Tip",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Wavy Stripes",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R002",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf Margin",
        "Symptom_Color": "Bleached Grey-White",
        "Symptom_Shape": "Leaf Curling",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R003",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf Margin",
        "Symptom_Color": "Bleached Grey-White",
        "Symptom_Shape": "Wavy Stripes",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R004",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Whole Plant",
        "Symptom_Color": "Greyish-Green",
        "Symptom_Shape": "Rolling",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R005",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Whole Plant",
        "Symptom_Color": "Greyish-Green",
        "Symptom_Shape": "Wilting",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R006",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow",
        "Symptom_Shape": "Wavy Stripes",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R007",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Greenish-Grey",
        "Symptom_Shape": "Water Soaked Streaks",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R008",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Whole Plant",
        "Symptom_Color": "Pale Yellow",
        "Symptom_Shape": "Wilting",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R009",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf Tip",
        "Symptom_Color": "Yellow",
        "Symptom_Shape": "Wavy Stripes",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R010",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf Collar",
        "Symptom_Color": "Pale Yellow",
        "Symptom_Shape": "Wavy Stripes",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R011",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Panicle Neck",
        "Symptom_Color": "Dark Brown-Black",
        "Symptom_Shape": "Rotting Band",
        "Disease": "Neck Blast"
    },
    {
        "rule_id": "R012",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Panicle",
        "Symptom_Color": "Dark Brown-Black",
        "Symptom_Shape": "Rotting",
        "Disease": "Neck Blast"
    },
    {
        "rule_id": "R013",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Neck",
        "Symptom_Color": "Dark Brown-Black",
        "Symptom_Shape": "Girdling Band",
        "Disease": "Neck Blast"
    },
    {
        "rule_id": "R014",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Panicle Neck",
        "Symptom_Color": "Dark Brown-Black",
        "Symptom_Shape": "Rotting Band",
        "Disease": "Neck Blast"
    },
    {
        "rule_id": "R015",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Panicle",
        "Symptom_Color": "Dark Brown-Black",
        "Symptom_Shape": "Rotting",
        "Disease": "Neck Blast"
    },
    {
        "rule_id": "R016",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Neck",
        "Symptom_Color": "Dark Brown-Black",
        "Symptom_Shape": "Girdling Band",
        "Disease": "Neck Blast"
    },
    {
        "rule_id": "R017",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Panicle Neck",
        "Symptom_Color": "Dark Brown-Black",
        "Symptom_Shape": "Rotting Band",
        "Disease": "Neck Blast"
    },
    {
        "rule_id": "R018",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Panicle",
        "Symptom_Color": "Dark Brown-Black",
        "Symptom_Shape": "Rotting",
        "Disease": "Neck Blast"
    },
    {
        "rule_id": "R019",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Neck",
        "Symptom_Color": "Dark Brown-Black",
        "Symptom_Shape": "Girdling Band",
        "Disease": "Neck Blast"
    },
    {
        "rule_id": "R020",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Greyish-Green",
        "Symptom_Shape": "Rolling",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R021",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Wavy Stripes",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R022",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow",
        "Symptom_Shape": "Wilting",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R023",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellowish-White",
        "Symptom_Shape": "Wavy Lesions",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R024",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Whole Plant",
        "Symptom_Color": "Greyish-Green",
        "Symptom_Shape": "Wilting",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R025",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf Margin",
        "Symptom_Color": "Bleached Grey-White",
        "Symptom_Shape": "Leaf Curling",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R026",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf Tip",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Wavy Stripes",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R027",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf Margin",
        "Symptom_Color": "Bleached Grey-White",
        "Symptom_Shape": "Leaf Curling",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R028",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Greenish-Grey",
        "Symptom_Shape": "Water Soaked Streaks",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R029",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Whole Plant",
        "Symptom_Color": "Pale Yellow",
        "Symptom_Shape": "Wilting",
        "Disease": "Bacterial Leaf Blight (BLB)"
    },
    {
        "rule_id": "R030",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Dark Green",
        "Symptom_Shape": "Water Soaked Streaks",
        "Disease": "Suspected Bacterial Leaf Streaks"
    },
    {
        "rule_id": "R031",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Whole Plant",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Stunted",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R032",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf Tip",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Stripes",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R033",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Whole Plant",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Twisted Leaves",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R034",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf Tip",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Mottled",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R035",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Panicle",
        "Symptom_Color": "Discolored",
        "Symptom_Shape": "Incomplete Emergence",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R036",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Husk",
        "Symptom_Color": "Discolored",
        "Symptom_Shape": "Empty Grains",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R037",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Discoloration",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R038",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Pale Yellow",
        "Symptom_Shape": "Mottled",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R039",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf Tip",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Stripes",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R040",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Pale Green-Whitish",
        "Symptom_Shape": "Interveinal Stripes",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R041",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Dark Brown-Yellow",
        "Symptom_Shape": "Oval Spots",
        "Disease": "Brown Spot"
    },
    {
        "rule_id": "R042",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Grain",
        "Symptom_Color": "Blackish-Brown",
        "Symptom_Shape": "Discoloration",
        "Disease": "Brown Spot"
    },
    {
        "rule_id": "R043",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Dark Brown",
        "Symptom_Shape": "Oval Spots",
        "Disease": "Brown Spot"
    },
    {
        "rule_id": "R044",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow",
        "Symptom_Shape": "Oval Spots",
        "Disease": "Brown Spot"
    },
    {
        "rule_id": "R045",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Brown",
        "Symptom_Shape": "Oval Spots",
        "Disease": "Brown Spot"
    },
    {
        "rule_id": "R046",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Brown",
        "Symptom_Shape": "Circular",
        "Disease": "Brown Spot"
    },
    {
        "rule_id": "R047",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Seedling",
        "Symptom_Color": "Brown",
        "Symptom_Shape": "Scorched",
        "Disease": "Brown Spot"
    },
    {
        "rule_id": "R048",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Seedling",
        "Symptom_Color": "Brown",
        "Symptom_Shape": "Dead",
        "Disease": "Brown Spot"
    },
    {
        "rule_id": "R049",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Seedling",
        "Symptom_Color": "Yellow",
        "Symptom_Shape": "Scorched",
        "Disease": "Brown Spot"
    },
    {
        "rule_id": "R050",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Seedling",
        "Symptom_Color": "Yellow",
        "Symptom_Shape": "Dead",
        "Disease": "Brown Spot"
    },
    {
        "rule_id": "R051",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Narrow Linear Streaks between Veins",
        "Disease": "Bacterial Leaf Streak"
    },
    {
        "rule_id": "R052",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Dark Green",
        "Symptom_Shape": "Water Soaked Streaks",
        "Disease": "Bacterial Leaf Streak"
    },
    {
        "rule_id": "R053",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Dark Green",
        "Symptom_Shape": "Narrow Linear Streaks",
        "Disease": "Bacterial Leaf Streak"
    },
    {
        "rule_id": "R054",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Dark Brown",
        "Symptom_Shape": "Water Soaked Streaks",
        "Disease": "Bacterial Leaf Streak"
    },
    {
        "rule_id": "R055",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Narrow Linear Streaks",
        "Disease": "Bacterial Leaf Streak"
    },
    {
        "rule_id": "R056",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Discoloration",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R057",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Rusty-Brown",
        "Symptom_Shape": "Rust-Colored Spots",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R058",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow",
        "Symptom_Shape": "Discoloration",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R059",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Whole Plant",
        "Symptom_Color": "Not Available",
        "Symptom_Shape": "Stunted Growth",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R060",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Rusty-Brown",
        "Symptom_Shape": "Small Spots",
        "Disease": "Rice Tungro"
    },
    {
        "rule_id": "R061",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Grey-Brown",
        "Symptom_Shape": "Diamond",
        "Disease": "Leaf Blast"
    },
    {
        "rule_id": "R062",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Dark Green-Grey",
        "Symptom_Shape": "Tiny Water-Soaked Specks",
        "Disease": "Leaf Blast"
    },
    {
        "rule_id": "R063",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Brown",
        "Symptom_Shape": "Small Round Specks",
        "Disease": "Leaf Blast"
    },
    {
        "rule_id": "R064",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf Collar",
        "Symptom_Color": "Dark Brown-Black",
        "Symptom_Shape": "Rotting Band",
        "Disease": "Leaf Blast"
    },
    {
        "rule_id": "R065",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Greyish-Brown",
        "Symptom_Shape": "Diamond",
        "Disease": "Leaf Blast"
    },
    {
        "rule_id": "R066",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Brown",
        "Symptom_Shape": "Small Round Specks",
        "Disease": "Leaf Blast"
    },
    {
        "rule_id": "R067",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Dark Green-Grey",
        "Symptom_Shape": "Tiny Water-Soaked Specks",
        "Disease": "Leaf Blast"
    },
    {
        "rule_id": "R068",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Greyish-Brown",
        "Symptom_Shape": "Small Round Specks",
        "Disease": "Leaf Blast"
    },
    {
        "rule_id": "R069",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Greyish-Brown",
        "Symptom_Shape": "Diamond",
        "Disease": "Leaf Blast"
    },
    {
        "rule_id": "R070",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Panicle",
        "Symptom_Color": "Dark Brown",
        "Symptom_Shape": "Rotting",
        "Disease": "Bacterial Panicle Blight"
    },
    {
        "rule_id": "R071",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Grain",
        "Symptom_Color": "Dark Brown",
        "Symptom_Shape": "Discoloration",
        "Disease": "Bacterial Panicle Blight"
    },
    {
        "rule_id": "R072",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Panicle",
        "Symptom_Color": "Yellowish-Brown",
        "Symptom_Shape": "Discoloration",
        "Disease": "Bacterial Panicle Blight"
    },
    {
        "rule_id": "R073",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Panicle",
        "Symptom_Color": "Dark Brown",
        "Symptom_Shape": "Small Spots on Glumes",
        "Disease": "Bacterial Panicle Blight"
    },
    {
        "rule_id": "R074",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Rice Husk",
        "Symptom_Color": "Light Grey",
        "Symptom_Shape": "Discoloration",
        "Disease": "Bacterial Panicle Blight"
    },
    {
        "rule_id": "R075",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Panicle",
        "Symptom_Color": "Dark Brown",
        "Symptom_Shape": "Rotting",
        "Disease": "Bacterial Panicle Blight"
    },
    {
        "rule_id": "R076",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Grain",
        "Symptom_Color": "Dark Brown",
        "Symptom_Shape": "Discoloration",
        "Disease": "Bacterial Panicle Blight"
    },
    {
        "rule_id": "R077",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Greyish-Brown",
        "Symptom_Shape": "Spindle",
        "Disease": "Leaf Blast"
    },
    {
        "rule_id": "R078",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf Sheath",
        "Symptom_Color": "Brown",
        "Symptom_Shape": "Discoloration",
        "Disease": "Bacterial Panicle Blight"
    },
    {
        "rule_id": "R079",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Panicle",
        "Symptom_Color": "Brown",
        "Symptom_Shape": "Rotting",
        "Disease": "Bacterial Panicle Blight"
    },
    {
        "rule_id": "R080",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow-Brown",
        "Symptom_Shape": "Hopperburn",
        "Disease": "Brown Planthopper"
    },
    {
        "rule_id": "R081",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Whole Plant",
        "Symptom_Color": "Brown",
        "Symptom_Shape": "Drying",
        "Disease": "Brown Planthopper"
    },
    {
        "rule_id": "R082",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Whole Plant",
        "Symptom_Color": "Brown",
        "Symptom_Shape": "CIrcular Patches of Dying and Lodging",
        "Disease": "Brown Planthopper"
    },
    {
        "rule_id": "R083",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow-Brown",
        "Symptom_Shape": "Hopperburn",
        "Disease": "Brown Planthopper"
    },
    {
        "rule_id": "R084",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Whole Plant",
        "Symptom_Color": "Brown",
        "Symptom_Shape": "Scorched Appearance",
        "Disease": "Brown Planthopper"
    },
    {
        "rule_id": "R085",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow-Brown",
        "Symptom_Shape": "Coalescing",
        "Disease": "Suspected Bacterial Leaf Streaks"
    },
    {
        "rule_id": "R086",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Dark Green",
        "Symptom_Shape": "Water Soaked Streaks",
        "Disease": "Suspected Bacterial Leaf Streaks"
    },
    {
        "rule_id": "R087",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Narrow Linear Streaks",
        "Disease": "Suspected Bacterial Leaf Streaks"
    },
    {
        "rule_id": "R088",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Dark Green",
        "Symptom_Shape": "Water Soaked Streaks",
        "Disease": "Suspected Bacterial Leaf Streaks"
    },
    {
        "rule_id": "R089",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Narrow Linear Streaks",
        "Disease": "Suspected Bacterial Leaf Streaks"
    },
    {
        "rule_id": "R090",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf Sheath",
        "Symptom_Color": "Greenish-Grey",
        "Symptom_Shape": "Oval Spots",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R091",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf Sheath",
        "Symptom_Color": "Grey-Brown",
        "Symptom_Shape": "Irregular Blotches",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R092",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf Sheath",
        "Symptom_Color": "Grey-Brown",
        "Symptom_Shape": "Snakeskin Pattern",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R093",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf Sheath",
        "Symptom_Color": "Greyish-Brown",
        "Symptom_Shape": "Irregular Blotches",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R094",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf Sheath",
        "Symptom_Color": "Greyish-Brown",
        "Symptom_Shape": "Snakeskin Pattern",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R095",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf Sheath",
        "Symptom_Color": "Greenish-Grey",
        "Symptom_Shape": "Elliptical Spots",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R096",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf Sheath",
        "Symptom_Color": "Greenish-Grey",
        "Symptom_Shape": "Irregular Blotches",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R097",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Brown",
        "Symptom_Shape": "Blighted",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R098",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Grey",
        "Symptom_Shape": "Dried",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R099",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf Sheath",
        "Symptom_Color": "Greenish-Grey",
        "Symptom_Shape": "Oval Spots",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R100",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Boot",
        "Symptom_Color": "Reddish-Brown",
        "Symptom_Shape": "Irregular Blotches",
        "Disease": "Sheath Rot"
    },
    {
        "rule_id": "R101",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Panicle",
        "Symptom_Color": "Reddish-Brown",
        "Symptom_Shape": "Incomplete Emergence",
        "Disease": "Sheath Rot"
    },
    {
        "rule_id": "R102",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf Sheath",
        "Symptom_Color": "Greyish-Brown",
        "Symptom_Shape": "Irregular Rotting Spots",
        "Disease": "Sheath Rot"
    },
    {
        "rule_id": "R103",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Flag Leaf Sheath",
        "Symptom_Color": "Reddish-Brown",
        "Symptom_Shape": "Discoloration",
        "Disease": "Sheath Rot"
    },
    {
        "rule_id": "R104",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Panicle",
        "Symptom_Color": "Not Available",
        "Symptom_Shape": "Partially Emerged",
        "Disease": "Sheath Rot"
    },
    {
        "rule_id": "R105",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Panicle",
        "Symptom_Color": "Brown",
        "Symptom_Shape": "Rotting",
        "Disease": "Sheath Rot"
    },
    {
        "rule_id": "R106",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Florets",
        "Symptom_Color": "Reddish-Brown",
        "Symptom_Shape": "Discoloration",
        "Disease": "Sheath Rot"
    },
    {
        "rule_id": "R107",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf Sheath",
        "Symptom_Color": "Whitish - grey brown",
        "Symptom_Shape": "Enlarging Patches",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R108",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf Sheath",
        "Symptom_Color": "Greyish-White with BrownMargins",
        "Symptom_Shape": "Oval Lesions",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R109",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf Sheath and Leaf Blade",
        "Symptom_Color": "Greenish-Grey",
        "Symptom_Shape": "Spreading Lesions",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R110",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Grey-Brown",
        "Symptom_Shape": "Diamond",
        "Disease": "Rice Blast"
    },
    {
        "rule_id": "R111",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Dark Green-Grey",
        "Symptom_Shape": "Tiny Water-Soaked Specks",
        "Disease": "Rice Blast"
    },
    {
        "rule_id": "R112",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Brown",
        "Symptom_Shape": "Small Round Specks",
        "Disease": "Rice Blast"
    },
    {
        "rule_id": "R113",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Greyish-Brown",
        "Symptom_Shape": "Diamond",
        "Disease": "Rice Blast"
    },
    {
        "rule_id": "R114",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Greyish-Brown",
        "Symptom_Shape": "Diamond",
        "Disease": "Rice Blast"
    },
    {
        "rule_id": "R115",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Greyish-Brown",
        "Symptom_Shape": "Spindle",
        "Disease": "Rice Blast"
    },
    {
        "rule_id": "R116",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf Sheath",
        "Symptom_Color": "Greenish-Grey",
        "Symptom_Shape": "Oval Spots",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R117",
        "Paddy_Category": "Fragrant Rice",
        "Affected_Part": "Leaf Sheath",
        "Symptom_Color": "Greenish-Grey",
        "Symptom_Shape": "Patch-Like Spots",
        "Disease": "Sheath Blight"
    },
    {
        "rule_id": "R118",
        "Paddy_Category": "Gluten Rice",
        "Affected_Part": "Whole Plant",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Discoloration",
        "Disease": "Suspected Rice Tungro"
    },
    {
        "rule_id": "R119",
        "Paddy_Category": "White Rice",
        "Affected_Part": "Leaf",
        "Symptom_Color": "Yellow-Orange",
        "Symptom_Shape": "Discoloration",
        "Disease": "Suspected Rice Tungro"
    }
]


def _norm(text):
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def build_disease_result(matched_names, symptoms, diseases_db):
    """Map matched disease name(s) to the full disease record from SQLite."""
    known = {_norm(d["name"]): d for d in diseases_db}

    # Padankan nama dalam RULES dengan nama penuh dalam Disease Library
    aliases = {
        "leafblast": "riceblast",
        "bacterialleafblight": "bacterialleafblightblb",
        "bacterialleafstreak": "bacterialleafstreakbls",
        "suspectedbacterialleafstreaks": "bacterialleafstreakbls",
        "bacterialpanicleblight": "bacterialpanicleblightbpb",
        "suspectedricetungro": "ricetungro",
    }

    if len(matched_names) == 1:
        name = matched_names[0]
        raw_key = _norm(name)
        # Cuba padankan nama terus dulu; kalau tak jumpa baru guna alias
        key = raw_key if raw_key in known else aliases.get(raw_key, raw_key)
        if key in known:
            return known[key]

    disease_name = ", ".join(matched_names) if matched_names else "Unidentified symptoms"
    return {
        "name": disease_name,
        "malay": "Knowledge base match; confirmation recommended",
        "risk": "Unrated",
        "icon": "🌾",
        "causes": "This is a screening match based on the selected crop and visible symptoms.",
        "symptoms": symptoms,
        "actions": [
            "Consult a local agricultural officer for confirmation",
        ],
    }


def forward_chaining(category, variety, part, color, shape, diseases_db):
    """Data-driven: User provides symptoms -> engine fires matching IF-THEN rules."""
    matches = [
        r for r in RULES
        if _norm(r["Paddy_Category"]) == _norm(category)
        and _norm(r["Affected_Part"]) == _norm(part)
        and _norm(r["Symptom_Color"]) == _norm(color)
        and _norm(r["Symptom_Shape"]) == _norm(shape)
    ]

    # Fallback: match without category if exact category match returns empty
    if not matches:
        matches = [
            r for r in RULES
            if _norm(r["Affected_Part"]) == _norm(part)
            and _norm(r["Symptom_Color"]) == _norm(color)
            and _norm(r["Symptom_Shape"]) == _norm(shape)
        ]

    matched_names = sorted({r["Disease"] for r in matches})
    summary = [
        f"Category: {category}",
        f"Variety: {variety}",
        f"Part: {part}",
        f"Color: {color}",
        f"Shape: {shape}",
    ]
    disease = build_disease_result(matched_names, summary, diseases_db)
    fired_rules = [
        {
            "rule_id": r["rule_id"],
            "explanation": (
                f"IF Paddy_Category = '{r['Paddy_Category']}' AND "
                f"Affected_Part = '{r['Affected_Part']}' AND "
                f"Symptom_Color = '{r['Symptom_Color']}' AND "
                f"Symptom_Shape = '{r['Symptom_Shape']}' "
                f"THEN Disease = '{r['Disease']}'."
            ),
        }
        for r in matches
    ]
    return disease, summary, fired_rules


def backward_chaining(target_disease, observed_facts, diseases_db):
    """Goal-driven: User selects a suspected disease -> engine verifies supporting rules."""
    candidate_rules = [
        r for r in RULES
        if _norm(r["Disease"]) == _norm(target_disease)
    ]

    matched_rules = [
        r for r in candidate_rules
        if all(_norm(r.get(k, "")) == _norm(v) for k, v in observed_facts.items() if v)
    ]

    summary = [f"{k.replace('_', ' ')}: {v}" for k, v in observed_facts.items() if v]
    confirmed = len(matched_rules) > 0

    if confirmed:
        disease = build_disease_result([target_disease], summary, diseases_db)
        fired_rules = [
            {
                "rule_id": r["rule_id"],
                "explanation": (
                    f"[CONFIRMED] IF Paddy_Category = '{r['Paddy_Category']}' AND "
                    f"Affected_Part = '{r['Affected_Part']}' AND "
                    f"Symptom_Color = '{r['Symptom_Color']}' AND "
                    f"Symptom_Shape = '{r['Symptom_Shape']}' "
                    f"THEN Disease = '{r['Disease']}'."
                ),
            }
            for r in matched_rules
        ]
    else:
        disease = {
            "name": f"{target_disease} (Not Confirmed)",
            "malay": "Hipotesis tidak disokong oleh simptom yang dipilih",
            "risk": "Low",
            "icon": "❓",
            "causes": (
                f"The symptoms you selected did not match any rule for {target_disease} "
                "in the knowledge base."
            ),
            "symptoms": summary or ["No matching symptoms confirmed"],
            "actions": [
                "Try Forward Chaining to screen without a preset disease",
                "Recheck the affected plant part, colour, and shape in good light",
                "Consult a local agricultural officer if the plant worsens",
            ],
        }
        fired_rules = [
            {
                "rule_id": "BC-000",
                "explanation": (
                    f"Hypothesis '{target_disease}' could not be proven because "
                    "no rule matched all selected facts."
                ),
            }
        ]
    return confirmed, disease, summary, fired_rules