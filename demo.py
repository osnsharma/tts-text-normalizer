"""Read a support reply aloud, and show what the normaliser refused to guess at."""

from ttsnorm import normalize

LINES = [
    "Your order of 2kg of coffee ships on 24 Dec 2026 at 3:30pm.",
    "It costs ₹1,299.50, and 12.5% of that is tax on 250g packs.",
    "Dr. Rao confirmed the 1st slot, about 3.2km from the depot.",
    "Use the code SAVE20 before 2027-01-31, e.g. on orders over Rs. 500.",
    "See St. John or Main St. for the 2nd pickup point.",
]

for line in LINES:
    result = normalize(line)
    print("written: %s" % result.text)
    print("spoken:  %s" % result.spoken)
    print("rewrites: %d, left alone: %d" % (len(result.trace), len(result.warnings)))
    print()

print("the last line in detail:")
print(normalize(LINES[-1]).describe())

print("\nreading the spoken text again changes nothing:")
again = normalize(normalize(LINES[0]).spoken)
print("  %s" % (again.trace == () and again.spoken == normalize(LINES[0]).spoken))
