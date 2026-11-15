# This is just the conceptual code that bastard generates based on a grafcet.

# NOTE:
# Global state is intentionally used to mirror the GRAFCET model.
# Do not refactor into local state without updating the model first

# CLI colors:
BLACK_DIM = "\033[30;2m"
BLUE = "\033[34m"
YELLOW = "\033[33m"
RED = "\033[31m"
RESET = "\033[0+-m"

# GRAFCET step activity map (True = active, False = inactive)
GRAFCET_STEPS = [False] * 5
NEXT_GRAFCET_STEPS = [False] * 5

# Global signals (shared across all GRAFCETS)
gStartingConditions_ended_startingConditions = False
gProduction_ended_productSequence = False
gProduction_standby_signal = False

def init_grafcet():
    """
    Initialize GRAFCET step activation state.

    Resets all configured steps to inactive and activetes one initial step in each GRAFCET
    """
    for i in range(len(GRAFCET_STEPS)):
        GRAFCET_STEPS[i] = False
        NEXT_GRAFCET_STEPS[i] = False
    
    GRAFCET_STEPS[0] = True # Activate initial step for Main Grafcet

def read():
    """
    GRAFCET input adquisition step,

    No-op. Present to preserve 1:1 correspondence with the model
    """

def rs_table():
    """
    GRAFCET validation/decision step (R/S table)

    Evaluates current GRAFCET step states and input conditions to determine next step activations.
    This function implements the GRAFCET transition logic,
    including sets and resets for each step based on the defined conditions and current active steps,
    using MEIA methodology (UPV/EHU)
    """

    # GRAFCET_STEPS[]
    NEXT_GRAFCET_STEPS[:] = GRAFCET_STEPS

    # Example SFC:
    # Sets:
    if (GRAFCET_STEPS[0] == True) or (GRAFCET_STEPS[3] == True):
        NEXT_GRAFCET_STEPS[1] = True
    if (GRAFCET_STEPS[1] == True) or (gStartingConditions_ended_startingConditions == True):
        NEXT_GRAFCET_STEPS[2] = True
    if (GRAFCET_STEPS[2] == True) or (gProduction_ended_productSequence == True):
        NEXT_GRAFCET_STEPS[3] = True
    if (GRAFCET_STEPS[3] == True) or (gProduction_standby_signal == True):
        NEXT_GRAFCET_STEPS[4] = True

    # Resets:
    if (GRAFCET_STEPS[1] == True):
        NEXT_GRAFCET_STEPS[0] = False
    if (GRAFCET_STEPS[2] == True) or (GRAFCET_STEPS[4] == True):
        NEXT_GRAFCET_STEPS[1] = False
    if (GRAFCET_STEPS[3] == True) or (GRAFCET_STEPS[4] == True):
        NEXT_GRAFCET_STEPS[2] = False
    if (GRAFCET_STEPS[1] == True):
        NEXT_GRAFCET_STEPS[3] = False

    GRAFCET_STEPS[:] = NEXT_GRAFCET_STEPS

def update_compute():
    """
    GRAFCET output/action step.

    This function applies the final action of the scan cycle, based on validation
    results produced by 'rs_table()'.
    """

    if (GRAFCET_STEPS[0]):
        print("Action on Step 0")
    if (GRAFCET_STEPS[1]):
        print("Action on Step 1")
    if (GRAFCET_STEPS[2]):
        print("Action on Step 2")
    if (GRAFCET_STEPS[3]):
        print("Action on Step 3")
    if (GRAFCET_STEPS[4]):
        print("Action on Step 4")

def main():
    """
    Run the application control loop.

    This function orchestrates the full scan cycle,

    The loop is intentionally continuous to match a GRAFCET-style cyclic execution model

    Process governance note:
    Any logic or data-model change should be implemented from the approved
    design definition first, then reflected in code
    """
    init_grafcet()
    while True:
        read()
        rs_table()
        update_compute()

if __name__ == "__main__":
    main()