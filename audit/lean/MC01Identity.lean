import MC01Evidence
namespace MathCore01
inductive EntityKind where
  | event | observation | assessment | decision | site
  deriving DecidableEq, BEq
structure EpisodeKey where
  registry : String
  patient : Nat
  episode : Nat
  deriving DecidableEq, BEq, Repr
structure Ref (_ : EntityKind) where
  episode : EpisodeKey
  key : Nat
  deriving DecidableEq, BEq, Repr
abbrev EventId := Ref .event
abbrev ObservationId := Ref .observation
abbrev AssessmentId := Ref .assessment
abbrev DecisionId := Ref .decision
abbrev SiteId := Ref .site
structure FormulaId where
  lexicon : String
  code : String
  deriving DecidableEq, BEq, Repr
structure ProcedureId where
  lexicon : String
  code : String
  deriving DecidableEq, BEq, Repr
def same {k : EntityKind} : Option (Ref k) → Option (Ref k) → Truth
  | some a,some b =>
    if a.episode.registry != b.episode.registry then .u
    else if a == b then .y else .n
  | _,_ => .u
structure ClockStamp where
  clock : String
  tick : Nat
  deriving DecidableEq, BEq, Repr
structure TimedEvent where
  event : EventId
  stamp : Option ClockStamp
  deriving Repr
/-- Strict order on a common resolved clock. Ties remain U under finite granularity. -/
def before (a b : TimedEvent) : Truth :=
  if a.event.episode.registry != b.event.episode.registry then .u
  else if a.event.episode != b.event.episode || a.event == b.event then .n
  else match a.stamp,b.stamp with
       | some x,some t =>
           if x.clock != t.clock || x.tick == t.tick then .u
           else if x.tick < t.tick then .y else .n
       | _,_ => .u
structure EventLink where
  occurred : Truth
  actual : Option EventId
  observationAbout : Option EventId
  observed : Truth
  deriving Repr
def EventLink.evalSlots (w : EventLink) : List Truth :=
  [w.occurred,same w.actual w.observationAbout,w.observed]

structure ObservationLink where
  prior : Option ObservationId
  current : Option ObservationId
  successorOf : Option ObservationId
  continuityWitness : Truth
  deriving Repr

def ObservationLink.continues (w : ObservationLink) : Truth :=
  match w.prior,w.current with
  | some a,some b =>
      if a.episode.registry != b.episode.registry then .u
      else if a.episode != b.episode || a == b then .n
      else FTIR.meet (same w.prior w.successorOf) w.continuityWitness
  | _,_ => FTIR.meet .u (FTIR.meet (same w.prior w.successorOf) w.continuityWitness)
end MathCore01
