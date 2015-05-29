from enum import Enum

class IbmSubscriptionStates(Enum):
    """possible states of an ibm subscription"""
    NONE = 0
    FREE_TRIAL = 1
    ACTIVE = 2
    FREE_TRIAL_EXPIRED = 3
    SUSPENDED = 4
    CANCELLED = 5


class IbmAccountStateManagement(object):
    """valid transitions of account state"""
    valid_subscription_transitions = {
        IbmSubscriptionStates.NONE: [IbmSubscriptionStates.FREE_TRIAL,
                                     IbmSubscriptionStates.ACTIVE],
        IbmSubscriptionStates.FREE_TRIAL: [IbmSubscriptionStates.ACTIVE,
                                           IbmSubscriptionStates.FREE_TRIAL_EXPIRED,
                                           IbmSubscriptionStates.CANCELLED],
        IbmSubscriptionStates.FREE_TRIAL_EXPIRED: [IbmSubscriptionStates.CANCELLED,
                                                   IbmSubscriptionStates.ACTIVE],
        IbmSubscriptionStates.ACTIVE: [IbmSubscriptionStates.SUSPENDED,
                                       IbmSubscriptionStates.CANCELLED],
        IbmSubscriptionStates.SUSPENDED: [IbmSubscriptionStates.CANCELLED,
                                          IbmSubscriptionStates.ACTIVE],
        IbmSubscriptionStates.CANCELLED: []
    }

    def is_transition_valid(self, initial_state, next_state):
        """checks if a transition is valid"""
        if initial_state is not None and next_state is not None:
            if isinstance(initial_state, IbmSubscriptionStates) and isinstance(next_state, IbmSubscriptionStates) \
                    and initial_state != next_state:
                if self.valid_subscription_transitions.get(initial_state).__contains__(next_state):
                    return True
        return False
