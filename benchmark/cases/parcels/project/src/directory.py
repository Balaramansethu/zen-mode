"""Who lives where."""
import json


class Directory:
    """The resident list of the building."""

    def __init__(self, path):
        """Take the path of the residents JSON file and load it."""
        with open(path, encoding="utf-8") as handle:
            self.residents = json.load(handle)

    def has_flat(self, flat):
        """Take a flat number and say whether anyone is listed for it."""
        return any(r["flat"] == flat for r in self.residents)

    def contact_for(self, flat):
        """Take a flat number and give its contact: the first resident listed, or None."""
        for resident in self.residents:
            if resident["flat"] == flat:
                return resident
        return None
