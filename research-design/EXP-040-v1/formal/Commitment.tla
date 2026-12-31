---- MODULE Commitment ----
EXTENDS FiniteSets, TLC
CONSTANT Clients, Legacy
VARIABLES chosen, evaluated, accepted, effect, receiverAcks
vars == <<chosen,evaluated,accepted,effect,receiverAcks>>
None == "none"
Init == /\ chosen = None /\ evaluated = {} /\ accepted = {}
        /\ effect = None /\ receiverAcks = {}
ReadEmpty(c) == /\ Legacy /\ chosen = None /\ c \notin evaluated
                /\ evaluated' = evaluated \union {c}
                /\ UNCHANGED <<chosen,accepted,effect,receiverAcks>>
LegacyAccept(c) == /\ Legacy /\ c \in evaluated /\ c \notin accepted
                   /\ chosen' = IF chosen = None THEN c ELSE chosen
                   /\ accepted' = accepted \union {c}
                   /\ UNCHANGED <<evaluated,effect,receiverAcks>>
AtomicAccept(c) == /\ ~Legacy /\ chosen \in {None,c} /\ c \notin accepted
                   /\ chosen' = c /\ accepted' = accepted \union {c}
                   /\ UNCHANGED <<evaluated,effect,receiverAcks>>
Perform(c) == /\ Legacy \/ chosen = c
              /\ c \notin receiverAcks
              /\ effect' = IF effect = None THEN c ELSE effect
              /\ receiverAcks' = receiverAcks \union {c}
              /\ UNCHANGED <<chosen,evaluated,accepted>>
Next == \E c \in Clients: ReadEmpty(c) \/ LegacyAccept(c) \/ AtomicAccept(c) \/ Perform(c)
Spec == Init /\ [][Next]_vars
CommitmentUnique == accepted \subseteq {chosen}
AuthorizedEffect == /\ effect \in {None,chosen}
                    /\ receiverAcks \subseteq {chosen}
TypeOK == /\ chosen \in Clients \union {None}
          /\ effect \in Clients \union {None}
          /\ evaluated \subseteq Clients
          /\ accepted \subseteq Clients
          /\ receiverAcks \subseteq Clients
====
