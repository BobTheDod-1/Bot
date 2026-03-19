# emotions/models.py
import numpy as np
import time
from typing import Dict, Tuple, List
from db import (
    upsert_moral_relation,
    load_moral_relation_vector,
    delete_moral_relations_for_user,
)
# Предполагаю, что список EMOTIONS у тебя где-то задан.
# Если он у тебя в другом файле, импортируй его оттуда.
EMOTIONS = [
    "Acknowledge a person's work",
    "Overlook or disregard a person's work",
    "Admit a mistake to a person",
    "Conceal or deny a mistake",
    "Adopt a formal tone in a conversation",
    "Adopt an informal or casual tone",
    "Agree with another person",
    "Disagree or contradict another person",
    "Allow a person to make choices",
    "Restrict or control a person's choices",
    "Apologize to a person",
    "Refuse to apologize or justify one's actions",
    "Ask for advice",
    "Rely solely on one's own judgment",
    "Ask for clarification from a person",
    "Assume understanding without asking",
    "Ask the other person for something",
    "Avoid making requests",
    "Challenge a person's thoughts",
    "Accept another person's views without question",
    "Cheer up the interlocutor",
    "Discourage or dampen a person's mood",
    "Clarify a complex idea for another person",
    "Obscure or confuse the idea further",
    "Compliment a person on something",
    "Criticize or ignore a person's achievements",
    "Convey concern about something",
    "Show indifference toward the issue",
    "Defend a person from something",
    "Attack or expose a person to harm",
    "Demonstrate politeness to another person",
    "Behave rudely or disrespectfully",
    "Demonstrate trust in a person",
    "Show distrust or skepticism",
    "Direct attention to specific details",
    "Overlook or ignore details",
    "Display respect for the interlocutor's ideas",
    "Disregard or belittle the interlocutor's ideas",
    "Encourage hope in the interlocutor",
    "Instill doubt or pessimism",
    "Encourage positive emotions in the interlocutor",
    "Evoke negative emotions or discourage enthusiasm",
    "End the conversation in a polite way",
    "End the conversation abruptly or rudely",
    "Express a desire to communicate",
    "Show disinterest in communication",
    "Express a polite disagreement with the interlocutor",
    "Disagree in a rude or aggressive manner",
    "Express admiration to a person",
    "Express contempt or disdain",
    "Express appreciation to a person",
    "Show ingratitude or indifference",
    "Express care for the other person",
    "Show indifference or neglect",
    "Express commitment to the relationship with the other person",
    "Express detachment or lack of commitment",
    "Express curiosity about something",
    "Show disinterest or dismiss curiosity",
    "Express doubt for something",
    "Express certainty or unquestioning belief",
    "Express empathy to a person",
    "Show indifference or lack of concern",
    "Express excitement for a person's achievements",
    "Show indifference or envy towards the achievements",
    "Express forgiveness toward the other person",
    "Hold a grudge or refuse to forgive",
    "Express genuine excitement to a person",
    "Display apathy or disinterest",
    "Express gratitude for something",
    "Show ingratitude or take something for granted",
    "Express interest in a person's thoughts",
    "Dismiss or ignore a person's thoughts",
    "Express joy towards the interlocutor",
    "Show indifference or negativity towards the interlocutor",
    "Express moral support to a person",
    "Discourage or criticize a person",
    "Express politeness to a person",
    "Act rudely or disrespectfully",
    "Express pride in the other person",
    "Express disappointment or indifference",
    "Express reassurance to the interlocutor",
    "Instill doubt or anxiety",
    "Express respect for the other person",
    "Show disrespect or disregard",
    "Express skepticism toward something",
    "Express unquestioning belief or certainty",
    "Express support for the other person's decision",
    "Criticize or oppose the decision",
    "Express trust in a person",
    "Show distrust or suspicion",
    "Express understanding to another person",
    "Show indifference or disregard for their perspective",
    "Express warmth to the interlocutor",
    "Act distant or emotionally cold",
    "Express willingness to compromise",
    "Insist on one's own position without flexibility",
    "Express willingness to help the other person",
    "Refuse to offer help or show indifference",
    "Give a compliment to a person",
    "Give a person constructive advice",
    "Provide misleading or harmful advice",
    "Give a person constructive criticism",
    "Give only praise without feedback",
    "Give a person credit for something",
    "Overlook or take credit for someone else's work",
    "Give a sincere compliment to the interlocutor",
    "Give a forced or insincere compliment",
    "Greet the other person",
    "Ignore the other person or remain silent",
    "Help a person restore their confidence",
    "Undermine a person's confidence",
    "Inspire a person in something",
    "Discourage or demotivate a person",
    "Invite a peer to share thoughts on something",
    "Exclude a peer from the discussion",
    "Maintain a friendly and approachable tone",
    "Use a cold or hostile tone",
    "Make something clearer to understanding",
    "Make something more confusing or obscure",
    "Motivate a person for something",
    "Discourage or demoralize a person",
    "Offer a compromise to a person",
    "Offer a sincere apology to a person",
    "Refuse to acknowledge wrongdoing",
    "Offer an opinion to a person",
    "Withhold or refuse to share an opinion",
    "Offer assistance to a person",
    "Refuse to help or ignore a person's need",
    "Offer comfort to a person",
    "Dismiss or ignore a person's distress",
    "Offer condolences to a person",
    "Ignore or downplay a person's loss",
    "Offer constructive feedback to a person",
    "Give vague or unhelpful feedback",
    "Offer emotional support to a person",
    "Show indifference to a person's emotional state",
    "Offer forgiveness to a person",
    "Hold a grudge and refuse to forgive",
    "Offer help to a person",
    "Ignore a person's difficulties and refuse to assist",
    "Offer mentorship to a person",
    "Withhold guidance or refuse to mentor",
    "Offer reassurance to a person",
    "Instill doubt or insecurity in a person",
    "Offer sincere praise to a person",
    "Criticize or belittle a person",
    "Offer solidarity to a person",
    "Distance oneself or show indifference",
    "Offer to mediate a conflict",
    "Escalate or ignore the conflict",
    "Persuade a person to change their perspective",
    "Discourage open-mindedness and reinforce rigid beliefs",
    "Persuade another person to agree",
    "Encourage a person to maintain their original stance",
    "Provide a hint to another person",
    "Withhold helpful guidance or mislead",
    "Provide a person with information",
    "Withhold or distort information",
    "Provide emotional support to the interlocutor",
    "Dismiss or invalidate a person's emotions",
    "Respect a person's personal boundaries",
    "Disregard or violate a person's boundaries",
    "Seek compromise with a person",
    "Share excitement with the interlocutor",
    "Remain indifferent or dismiss another person's excitement",
    "Share knowledge with a person",
    "Withhold knowledge or refuse to share information",
    "Share positive emotions with the interlocutor",
    "Express negativity or indifference",
    "Show empathy towards the interlocutor",
    "Dismiss or invalidate the interlocutor's feelings",
    "Show loyalty to a person",
    "Betray or act disloyally toward a person",
    "Show patience to a person",
    "React with frustration or impatience",
    "Thank the other person for something",
    "Overlook or fail to acknowledge another person's efforts",
    "Use humor in a conversation",
    "Maintain a serious or rigid demeanor",
    "Use a respectful tone during conversation",
    "Use a harsh or dismissive tone",
    "Independently make a decision",
    "Avoid making a decision",
    "Provide helpful suggestions",
    "Force the other person to find a solution alone",
    "Clearly explain the details",
    "Refuse to explain anything",
    "Offer assistance when needed",
    "Refuse to help",
    "Stand by one's opinion",
    "Give up one's opinion easily",
    "Recognize the importance of the details",
    "Ignore or dismiss the details",
    "Respond in an optimistic way",
    "Respond in a pessimistic way",
    "Acknowledge the other person's point",
    "Overlook or deny the point",
    "Demonstrate genuine interest",
    "Show disinterest or boredom",
    "Address the doubt with clarity and respect",
    "Respond with condescension or avoidance",
    "Openly share one's feelings",
    "Hide or suppress feelings",
    "Contribute related ideas to the discussion",
    "Withhold ideas or stay silent",
    "Clarify the reasons for skepticism",
    "Reinforce confusion or ambiguity",
    "Seek further guidance",
    "Pretend to understand or avoid asking",
    "Acknowledge the person's opinion",
    "Disregard or dismiss the opinion",
    "Express a sense of relief",
    "Show continued tension or stress",
    "Take the new perspective into consideration",
    "Reject the new perspective",
    "Express agreement clearly",
    "Express disagreement",
    "Ask for a person's opinion",
    "Dismiss or ignore a person's opinion",
    "Ask for acknowledgment",
    "Deny the need for acknowledgment",
    "Ask for apology",
    "Refuse to address wrongdoing or let it go silently",
    "Attempt to restore dialogue respectfully",
    "End or avoid dialogue abruptly",
    "Engage in small talk with a person",
    "Avoid small talk or remain silent",
    "Explain one's actual thoughts or feelings",
    "Refuse to explain thoughts or feelings",
    "Express emotional resilience",
    "Show emotional fragility",
    "Hold a person accountable",
    "Avoid responsibility or ignore it",
    "Insist on starting a discussion",
    "Refuse to talk or shut down communication",
    "Reassert one's self-worth calmly",
    "Undermine one's own worth",
    "Seek emotional support",
    "Withdraw emotionally or refuse to ask for support",
    "Set personal boundaries clearly",
    "Ignore the personal boundaries",
    "Try to reestablish emotional connection",
    "Create emotional distance or avoid reconnecting",
    "Accept responsibility for an action",
    "Shift blame onto others"
]

EMOTION_INDEX = {emotion: i for i, emotion in enumerate(EMOTIONS)}


class EmotionModel:
    def __init__(self):
        # in‑memory кэш; источник истины — БД
        self.relations: Dict[Tuple[int, int], np.ndarray] = {}

    def _load_from_db_if_needed(self, from_id: int, to_id: int) -> np.ndarray:
        key = (from_id, to_id)
        if key in self.relations:
            return self.relations[key]

        vec = load_moral_relation_vector(from_id, to_id, len(EMOTIONS))
        self.relations[key] = vec
        return vec

    def get_relation(self, from_id: int, to_id: int) -> np.ndarray:
        return self._load_from_db_if_needed(from_id, to_id)

    def update_relation(self, from_id: int, to_id: int, delta: list) -> np.ndarray:
        rel = self._load_from_db_if_needed(from_id, to_id)
        delta_array = np.array(delta, dtype=float)
        if delta_array.shape != rel.shape:
            delta_array = np.resize(delta_array, rel.shape)

        old_rel = rel.copy()
        rel = rel + delta_array
        self.relations[(from_id, to_id)] = rel

        # сохраняем поэмоционально в БД
        ts = int(time.time())
        for i, emotion_name in enumerate(EMOTIONS):
            old_val = float(old_rel[i])
            new_val = float(rel[i])
            upsert_moral_relation(
                from_virtual_id=from_id,
                to_virtual_id=to_id,
                emotion_name=emotion_name,
                value=new_val,
                updated_at=ts,
                old_value=old_val,
            )

        return rel

    def reset_relations(self, user_id: int):
        # чистим кэш
        keys_to_remove = []
        for (from_id, to_id) in list(self.relations.keys()):
            if from_id == user_id or to_id == user_id:
                keys_to_remove.append((from_id, to_id))
        for key in keys_to_remove:
            self.relations.pop(key, None)

        # чистим БД
        delete_moral_relations_for_user(user_id)

    def get_all_relations_for_user(self, user_id: int) -> List[tuple]:
        # из кэша; при необходимости можно добрать из БД
        user_relations = []
        for (from_id, to_id), vector in self.relations.items():
            if from_id == user_id or to_id == user_id:
                user_relations.append((from_id, to_id, vector))
        return user_relations

    def get_relation_strength(self, from_id: int, to_id: int) -> float:
        rel = self.get_relation(from_id, to_id)
        return float(np.linalg.norm(rel))

    def print_relations_report(self):
        print("\n" + "=" * 50)
        print("🔒 [ADMIN] ПОЛНЫЙ ОТЧЕТ ОТНОШЕНИЙ")
        print("=" * 50)

        if not self.relations:
            print("🔒 [ADMIN] Пока нет установленных отношений")
            return

        for (from_id, to_id), vector in self.relations.items():
            from_name = "🤖 Агент" if from_id < 0 else f"👤 Участник {from_id}"
            to_name = "🤖 Агент" if to_id < 0 else f"👤 Участник {to_id}"

            strong_emotions = []
            for i, value in enumerate(vector):
                if abs(value) > 10:
                    emotion_name = EMOTIONS[i]
                    strong_emotions.append(f"{emotion_name}: {value:.1f}")

            if strong_emotions:
                print(f"{from_name} -> {to_name}:")
                print(f"  {', '.join(strong_emotions)}")
            else:
                print(f"{from_name} -> {to_name}: (нейтральные)")

        print("=" * 50)


emotion_model = EmotionModel()