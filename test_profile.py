
from backend.database import (
    get_user_profile,
    save_user_profile
)

# Save test profile
test_profile = {
    "name": "MemoryOS Test User",
    "learning_preferences": "Beginner-friendly explanations",
    "interests": "Artificial Intelligence, Machine Learning",
    "career_goals": "Software Engineering",
    "response_style": "Step-by-step"
}

save_user_profile(test_profile)

# Retrieve saved profile
profile = get_user_profile()

print("PROFILE RETRIEVED SUCCESSFULLY:")
print(profile)

# Verify persistence
assert profile["name"] == "MemoryOS Test User"
assert profile["learning_preferences"] == "Beginner-friendly explanations"

print("\nTEST PASSED!")
