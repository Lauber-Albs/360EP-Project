class FailureReasons():
    """This class holds all reasons for failure getting output."""
    def __init__(self):
        """Initialize."""
        self.house_too_new = "Bygningen er bygget efter 2014 og er derfor " \
            + "irrelevant ift. optimering, da bygningen er bygget for nylig."
        self.incorrect_address = "En ugyldig adresse blev indtastet. Prøv igen."


# Instantiate
failure_reasons = FailureReasons()
