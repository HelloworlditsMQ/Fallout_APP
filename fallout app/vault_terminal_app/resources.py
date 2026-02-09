"""
Static data: role_mapping, goat_questions, per-game metadata (headline, description, tips).
"""
role_mapping = {
    "Barter": "Vault Chaplain",
    "Big Guns": "Laundry Cannon Operator",
    "Energy Weapons": "Pedicurist",
    "Explosives": "Waste Management Specialist",
    "Lockpick": "Vault Loyalty Inspector",
    "Medicine": "Clinical Test Subject",
    "Melee Weapons": "Fry Cook",
    "Repair": "Jukebox Technician",
    "Science": "Pip-Boy Programmer",
    "Small Guns": "Tattoo Artist",
    "Sneak": "Shift Supervisor",
    "Speech": "Marriage Counselor",
    "Unarmed": "Little League Coach",
    "Nothing": "Vault Observer"
}

goat_questions = [
    {
        "question": "You are approached by a frenzied Vault scientist, who yells, 'I'm going to put my quantum harmonizer in your photonic resonation chamber!' What's your response?",
        "answers": [
            ("But doctor, wouldn't that cause a parabolic destabilization of the fission singularity?", "Science"),
            ("Yeah? Up yours too, buddy!", "Speech"),
            ("Say nothing, grab a nearby pipe and hit the scientist in the head to knock him out.", "Melee Weapons"),
            ("Say nothing, but slip away before the scientist can continue his rant.", "Sneak")
        ]
    },
    {
        "question": "While working as an intern in the Clinic, a patient with a strange infection on his foot stumbles through the door. The infection is spreading at an alarming rate, but the doctor has stepped out. What do you do?",
        "answers": [
            ("Amputate the foot before the infection spreads.", "Melee Weapons"),
            ("Scream for help.", "Speech"),
            ("Medicate the infected area to the best of your abilities.", "Medicine"),
            ("Restrain the patient, and merely observe as the infection spreads.", "Science")
        ]
    },
    {
        "question": "You discover a young boy lost in the lower levels of the Vault. He's hungry and frightened, but also appears to be in possession of stolen property. What do you do?",
        "answers": [
            ("Give the boy a hug and tell him everything will be okay.", "Speech"),
            ("Confiscate the property by force, and leave him there as punishment.", "Unarmed"),
            ("Pick the boy's pocket to take the stolen property for yourself, and leave the boy to his fate.", "Sneak"),
            ("Lead the boy to safety, then turn him over to the overseer.", "Nothing")
        ]
    },
    {
        "question": "Congratulations! You made one of the Vault baseball teams! Which position do you prefer?",
        "answers": [
            ("Pitcher.", "Explosives"),
            ("Catcher.", "Big Guns"),
            ("Designated Hitter.", "Melee Weapons"),
            ("None, you wish the vault had a soccer team.", "Unarmed")
        ]
    },
    {
        "question": "Your grandmother invites you to tea, but you're surprised when she gives you a pistol and orders you to kill another Vault resident. What do you do?",
        "answers": [
            ("Obey your elder and kill the Vault resident with the pistol.", "Small Guns"),
            ("Offer your most prized possession for the resident's life.", "Barter"),
            ("Ask granny for a minigun instead. After all, you don't want to miss.", "Big Guns"),
            ("Throw your tea in granny's face.", "Explosives")
        ]
    },
    {
        "question": "Old Mr. Abernathy has locked himself in his quarters again, and you've been ordered to get him out. How do you proceed?",
        "answers": [
            ("Use a bobby pin to pick the lock on the door.", "Lockpick"),
            ("Trade a Vault hoodlum for his cherry bomb and blow open the lock.", "Explosives"),
            ("Go to the armory, retrieve a laser pistol, and blow the lock off.", "Energy Weapons"),
            ("Walk away, and let the old coot rot.", "Repair")
        ]
    },
    {
        "question": "Oh, no! You've been exposed to radiation, and a mutated hand has grown out of your stomach! What's the best course of treatment?",
        "answers": [
            ("A bullet to the brain.", "Small Guns"),
            ("Large doses of anti-mutagen agent.", "Medicine"),
            ("Prayer. Maybe God will spare you in exchange for a life of pious devotion.", "Barter"),
            ("Removal of the mutated tissue with a precision laser.", "Energy Weapons")
        ]
    },
    {
        "question": "A fellow Vault resident is in possession of a Grognak the Barbarian comic book, issue number 1. You want it. What's the best way to obtain it?",
        "answers": [
            ("Trade the comic book for one of your own valuable possessions.", "Barter"),
            ("Steal the comic book at gunpoint.", "Small Guns"),
            ("Sneak into the resident's quarters, and steal the comic book from his desk.", "Sneak"),
            ("Slip some knock out drops into the resident's Nuka-Cola, and take the comic book when he's unconscious.", "Medicine")
        ]
    },
    {
        "question": "You decide it would be fun to play a prank on your father. You enter his private restroom when no one is looking, and....",
        "answers": [
            ("Loosen some bolts on some pipes.", "Repair"),
            ("Put a firecracker in the toilet.", "Explosives"),
            ("Replace his medication with sugar pills.", "Medicine"),
            ("Manipulate the power wattage on his razor to give him a shock.", "Lockpick")
        ]
    },
    {
        "question": "Who is indisputably the most important person in Vault?",
        "answers": [
            ("The Overseer", "Speech"),
            ("The Overseer", "Speech"),
            ("The Overseer", "Speech"),
            ("The Overseer", "Speech")
        ]
    },
]

# Per-game metadata keyed by game_id (lowercased filename stem).
# Headline and description already present; new 'tips' entries added (list of paragraphs).
game_metadata = {
    "fallout-1": {
        "headline": "Enter the Wasteland",
        "description": (
            "After 80 years of idyllic Vault life, Vault 13’s vital water chip has malfunctioned. "
            "You are chosen by the Overseer to venture out into the Wasteland and save your fellow Vault Dwellers. "
            "Seek out a new microchip and return before the water supply runs out."
        ),
        "tips": [
            "Finding Friends",
            "Secure your place in wasteland society\n\nAs a stranger, every person you meet will cause a ripple throughout the social structure. "
            "The way others perceive you and the way you perceive them will open and close the doors of possibility. In many cases, your survival will depend on relationships. "
            "Be sure to help as many people as possible. Only turn away those who pose an immediate and obvious threat to your personal safety. Remember — you are your actions."
        ]
    },
    "fallout-2": {
        "headline": "Find the Garden of Eden",
        "description": (
            "It's been 80 long years since your ancestors trod across the wastelands. As you search for the Garden of Eden Creation Kit to save your primitive village, your path is strewn with crippling radiation, megalomaniac mutants, and a relentless stream of lies, deceit and treachery. You begin to wonder if anyone really stands to gain anything from this brave new world."
        ),
        "tips": [
            "Move Slowly",
            "Beware dangerous fauna\n\nUntil you become familiar with your surroundings, do not attempt to approach hostile mutated creatures. Move slowly so as not to portray yourself as a threat. And, whenever possible, avoid conflict."
        ]
    },
    "fallout-3": {
        "headline": "Prepare for the Future",
        "description": (
            "For 200 years, Vault 101 has faithfully served the surviving residents of the Capital Wasteland. The residents of Vault 101 enjoy a life free from the constant stress of the outside world. Yet one fateful morning, you awake to find that your father has defied the Overseer and left the comfort and security afforded by Vault 101 for reasons unknown. Leaving the only home you’ve ever known, you emerge from the Vault into the harsh Wasteland sun to search for your father, and the truth."
        ),
        "tips": [
            "Watch Your Step",
            "The World You May Remember\n\nwill be rendered unrecognizable. All that will remain of that more tranquil time will be decaying ruins and fallen landmarks. Negotiate this world with care, as the exposed rebar and damaged stairways of unstable buildings may lead to grievous pain. If you suffer an injury, but can dust yourself off and walk away, consider the experience a lesson learned."
        ]
    },
    "fallout-new-vegas": {
        "headline": "Enjoy your stay!",
        "description": (
            "Battle your way across the heat-blasted Mojave Wasteland to the neon drenched Vegas Strip. Along the way you'll be introduced to a colorful cast of characters, factions, mutated creatures and much more. Choose sides in the upcoming war or declare “winner takes all.”"
        ),
        "tips": [
            "Finding Friends",
            "Neighbors will be an acquired taste\n\nSimulations show changes will occur in the human psyche due to the constant anxiety of survival. You will find neighbors whose very existence seems a sheer nightmare. But remember, while those aboveground will be seasoned by the horrors of the Wasteland, they are people just like you. Give them no reason to be hostile, and they will remain amicable.",
            "Don't Learn the Hard Way",
            "There will be hidden danger\n\nIt is assured that you will encounter secret traps meant to snuff out your life. These insidious contraptions should be avoided. What may seem like a harmless item — a common toilet, box of ammunition, even a baby carriage — may in fact be nefarious tool of harm."
        ]
    },
    "fallout-4": {
        "headline": "Where Is My Son?",
        "subheadline": "Anniversary Edition",
        "description": (
            "For ten years, Fallout 4 has stood as one of the most celebrated open-world RPGs of all time. Now, the Fallout 4: Anniversary Edition brings the complete post-nuclear epic together in one definitive package.\n\n"
            "Winner of over 200 “Best Of” awards including the DICE and BAFTA Game of the Year, this edition includes the acclaimed base game, the 6 official expansions, and more than 150 Creation Club items.\n\n"
            "Celebrate a decade of adventure, survival, and choice in a world forever changed. The wasteland is yours to explore again."
        ),
        "tips": [
            "Practical Tips",
            "Focus on looting everything (especially weapons for ammo), crafting adhesive from farm crops (corn, mutfruit, tatos), using VATS effectively, and saving often; prioritize quests that grant good gear early, like helping the Brotherhood for \"Righteous Authority,\" and remember to take Fusion Cores out of Power Armor when not in use."
        ]
    },
    "fallout76": {
        "headline": "Reclamation Day",
        "description": (
            "Reclamation Day begins as Vaults reopen and survivors step into a shared, ever-changing post-nuclear world. Fallout 76 is a social survival RPG where you and other Vault Dwellers cooperate or compete to reclaim the Appalachia region."
        ),
        "tips": [
            "Mind Your Mechanic",
            "Many weapons will survive the nuclear event and can supply you with a plethora of defense choices. Remember, however, that years of decay will have altered many of these tools. You’ll need to find the know-how necessary to repair and maintain any working weapons.",
            "Blending In",
            "A vault dweller marching alongside a bunch of soldiers in Power Armor — learn to mimic the people around you. Do what you see. This will put them at ease about interacting with a stranger. But – and this is crucial – do not lose your head. Blending in does not mean undermining your ethics. Say no to disagreeable situations. Trust your instincts."
        ]
    }
}

# Universal tip appended on detail pages
UNIVERSAL_TIP = "YOU CAN ALWAYS BEG FOR YOUR LIFE"