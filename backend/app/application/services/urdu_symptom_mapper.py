"""Urdu and Roman Urdu symptom mapping service."""

import re
from typing import Any

# Comprehensive Roman Urdu, Urdu, and English symptom mapping
# Maps common Pakistani expressions to standardized English symptom keys
URDU_SYMPTOM_MAPPING = {
    # Fever / Temperature
    "bukhar": "fever",
    "بخار": "fever",
    "tez bukhar": "fever",
    "high fever": "fever",
    "low fever": "fever",
    
    # Headache
    "sar dard": "headache",
    "sir dard": "headache",
    "سر درد": "headache",
    "sar main dard": "headache",
    "headache": "headache",
    "migraine": "headache",
    
    # Cough
    "khansi": "cough",
    "کھانسی": "cough",
    "khasi": "cough",
    "cough": "cough",
    "dry cough": "cough",
    "khushk khansi": "cough",
    
    # Chest Pain (EMERGENCY)
    "seene mein dard": "chest_pain",
    "seenay mein dard": "chest_pain",
    "seena dard": "chest_pain",
    "سینے میں درد": "chest_pain",
    "chest pain": "chest_pain",
    "chest mein dard": "chest_pain",
    "dil ka dard": "chest_pain",
    
    # Shortness of Breath (EMERGENCY)
    "sans lene mein takleef": "shortness_of_breath",
    "saans lene mein mushkil": "shortness_of_breath",
    "sans nahi aa rahi": "shortness_of_breath",
    "sans phoolna": "shortness_of_breath",
    "سانس لینے میں تکلیف": "shortness_of_breath",
    "shortness of breath": "shortness_of_breath",
    "breathing difficulty": "shortness_of_breath",
    "cant breathe": "shortness_of_breath",
    
    # Abdominal Pain
    "pait dard": "abdominal_pain",
    "pait mein dard": "abdominal_pain",
    "pet dard": "abdominal_pain",
    "پیٹ درد": "abdominal_pain",
    "stomach pain": "abdominal_pain",
    "abdominal pain": "abdominal_pain",
    
    # Dizziness / Vertigo
    "chakkar": "dizziness",
    "چکر": "dizziness",
    "chakkar aana": "dizziness",
    "sar ghumna": "dizziness",
    "dizziness": "dizziness",
    "vertigo": "dizziness",
    
    # Vomiting / Nausea
    "ulti": "vomiting",
    "qay": "vomiting",
    "قے": "vomiting",
    "ultiyan": "vomiting",
    "vomiting": "vomiting",
    "nausea": "nausea",
    "matli": "nausea",
    "متلی": "nausea",
    "jee machalna": "nausea",
    
    # Sore Throat
    "gala kharab": "sore_throat",
    "gale mein dard": "sore_throat",
    "throat pain": "sore_throat",
    "sore throat": "sore_throat",
    "گلا خراب": "sore_throat",
    
    # Runny Nose / Cold
    "nazla": "runny_nose",
    "zukam": "runny_nose",
    "نزلہ": "runny_nose",
    "زکام": "runny_nose",
    "runny nose": "runny_nose",
    "naak behna": "runny_nose",
    
    # Body Aches
    "jism dard": "body_aches",
    "badan dard": "body_aches",
    "جسم درد": "body_aches",
    "body pain": "body_aches",
    "body aches": "body_aches",
    "muscles dard": "body_aches",
    
    # Fatigue / Weakness
    "thakan": "fatigue",
    "تھکان": "fatigue",
    "kamzori": "weakness",
    "کمزوری": "weakness",
    "fatigue": "fatigue",
    "weakness": "weakness",
    "tired": "fatigue",
    
    # Diarrhea
    "dast": "diarrhea",
    "اسہال": "diarrhea",
    "loose motion": "diarrhea",
    "diarrhea": "diarrhea",
    "pait kharab": "diarrhea",
    
    # Constipation
    "qabz": "constipation",
    "قبض": "constipation",
    "constipation": "constipation",
    "pait saaf nahi": "constipation",
    
    # Back Pain
    "kamar dard": "back_pain",
    "کمر درد": "back_pain",
    "peeth dard": "back_pain",
    "back pain": "back_pain",
    "lower back pain": "back_pain",
    
    # Joint Pain
    "jorron mein dard": "joint_pain",
    "joron ka dard": "joint_pain",
    "جوڑوں میں درد": "joint_pain",
    "joint pain": "joint_pain",
    "gathiya": "joint_pain",
    
    # Eye Pain / Problems
    "ankh mein dard": "eye_pain",
    "آنکھ میں درد": "eye_pain",
    "eye pain": "eye_pain",
    "nazar kamzor": "vision_problems",
    "نظر کمزور": "vision_problems",
    
    # Ear Pain
    "kan mein dard": "ear_pain",
    "کان میں درد": "ear_pain",
    "ear pain": "ear_pain",
    
    # Toothache
    "dant dard": "toothache",
    "دانت درد": "toothache",
    "tooth pain": "toothache",
    "toothache": "toothache",
    
    # Rash / Skin Problems
    "khujli": "itching",
    "خارش": "itching",
    "jild ki khujli": "itching",
    "skin rash": "rash",
    "daane": "rash",
    "دانے": "rash",
    
    # Swelling
    "sujan": "swelling",
    "سوجن": "swelling",
    "swelling": "swelling",
    "phoola hua": "swelling",
    
    # Bleeding
    "khoon behna": "bleeding",
    "خون بہنا": "bleeding",
    "bleeding": "bleeding",
    
    # Difficulty Swallowing
    "nigalne mein takleef": "difficulty_swallowing",
    "nigalne mein mushkil": "difficulty_swallowing",
    "نگلنے میں تکلیف": "difficulty_swallowing",
    "difficulty swallowing": "difficulty_swallowing",
    
    # Loss of Consciousness (EMERGENCY)
    "behosh": "unconscious",
    "بے ہوش": "unconscious",
    "unconscious": "unconscious",
    "hosh kho dena": "unconscious",
    
    # Seizure (EMERGENCY)
    "daura": "seizure",
    "دورہ": "seizure",
    "mirgi ka daura": "seizure",
    "seizure": "seizure",
    "convulsions": "seizure",
    
    # Heart Palpitations
    "dil ki dharkan tez": "palpitations",
    "دل کی دھڑکن تیز": "palpitations",
    "palpitations": "palpitations",
    "heart racing": "palpitations",
    
    # High Blood Pressure
    "blood pressure ziada": "high_blood_pressure",
    "bp high": "high_blood_pressure",
    "hypertension": "hypertension",
    
    # Low Blood Pressure
    "blood pressure kam": "low_blood_pressure",
    "bp low": "low_blood_pressure",
    "hypotension": "hypotension",
    
    # Diabetes symptoms
    "sugar ziada": "high_blood_sugar",
    "diabetes": "diabetes",
    "sugar ki bimari": "diabetes",
    
    # Urination problems
    "peshab mein jalan": "burning_urination",
    "پیشاب میں جلن": "burning_urination",
    "bar bar peshab": "frequent_urination",
    
    # Sleep problems
    "neend na aana": "insomnia",
    "نیند نہ آنا": "insomnia",
    "insomnia": "insomnia",
    
    # Anxiety / Stress
    "ghabra": "anxiety",
    "فکر": "anxiety",
    "tension": "anxiety",
    "anxiety": "anxiety",
    "depression": "depression",
}


class UrduSymptomMapper:
    """Service to map Urdu/Roman Urdu symptoms to English standardized keys."""

    def __init__(self) -> None:
        """Initialize the mapper with symptom dictionary."""
        self.symptom_map = URDU_SYMPTOM_MAPPING

    def normalize_symptom(self, symptom: str) -> str:
        """Normalize a single symptom from Urdu/Roman Urdu to English.

        Args:
            symptom: Raw symptom string in any language

        Returns:
            Normalized English symptom key
        """
        # Clean the input
        cleaned = symptom.strip().lower()

        # Remove extra spaces
        cleaned = re.sub(r"\s+", " ", cleaned)

        # Direct lookup
        if cleaned in self.symptom_map:
            return self.symptom_map[cleaned]

        # Try partial matching for multi-word phrases
        # Check if any key phrase is contained in the input
        for urdu_phrase, english_key in self.symptom_map.items():
            if urdu_phrase in cleaned or cleaned in urdu_phrase:
                return english_key

        # If no match found, return cleaned input (will be handled by existing logic)
        # Convert spaces to underscores for consistency
        return re.sub(r"\s+", "_", cleaned)

    def normalize_symptoms_list(self, symptoms: list[str]) -> list[str]:
        """Normalize a list of symptoms.

        Args:
            symptoms: List of raw symptom strings

        Returns:
            List of normalized English symptom keys
        """
        return [self.normalize_symptom(symptom) for symptom in symptoms]

    def is_emergency_symptom(self, symptom: str) -> bool:
        """Check if a symptom (in any language) indicates an emergency.

        Args:
            symptom: Raw symptom string

        Returns:
            True if emergency symptom detected
        """
        normalized = self.normalize_symptom(symptom)

        # List of emergency symptom keys
        emergency_symptoms = {
            "chest_pain",
            "shortness_of_breath",
            "unconscious",
            "seizure",
            "severe_bleeding",
            "cant_breathe",
            "breathing_difficulty",
        }

        return normalized in emergency_symptoms


# Global instance for easy import
urdu_mapper = UrduSymptomMapper()
