class FailureReasons():
    """This class holds all reasons for failure getting output."""
    def __init__(self):
        """Initialize."""
        self.house_too_new = "The house/building is build after 2014 and " \
            + "are therefore irrelevant to optimization as it is too new."
        self.incorrect_address = "An incorrect address not existing was entered. " \
            + "Please try again." 


# Instantiate
failure_reasons = FailureReasons()
