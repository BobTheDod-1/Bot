MORAL_SCHEMAS = {
    "comradeship": {
        "name": "Приятельство",
        "description": "Симметричные дружеские отношения",
        "participant_roles": ["participant_a", "participant_b"],
        "conditions": {
            "participant_a_to_participant_b": [
                ("Demonstrate trust in a person", 0.2), 
                ("Maintain a friendly and approachable tone", 0.2), 
                ("Express genuine excitement to a person", 0.15)
            ],
            "participant_b_to_participant_a": [
                ("Demonstrate trust in a person", 0.2), 
                ("Maintain a friendly and approachable tone", 0.2), 
                ("Express genuine excitement to a person", 0.15)
            ]
        },
        "target_state": {
            "participant_a": {
                "Demonstrate trust in a person": 0.3,
                "Maintain a friendly and approachable tone": 0.35,
                "Express support for the other person's decision": 0.25,
                "Express genuine excitement to a person": 0.25
            },
            "participant_b": {
                "Demonstrate trust in a person": 0.3,
                "Maintain a friendly and approachable tone": 0.35,
                "Express support for the other person's decision": 0.25,
                "Express genuine excitement to a person": 0.25
            }
        },
        "actions": {
            "share_joke": {
                "description": "Поделиться шуткой",
                "author_delta": {
                    "Maintain a friendly and approachable tone": 0.12,
                    "Use humor in a conversation": 0.08
                },
                "target_delta": {
                    "Maintain a friendly and approachable tone": 0.1,
                    "Express genuine excitement to a person": 0.08
                }
            },
            "support_idea": {
                "description": "Поддержать идею",
                "author_delta": {
                    "Express support for the other person's decision": 0.1,
                    "Demonstrate trust in a person": 0.08
                },
                "target_delta": {
                    "Demonstrate trust in a person": 0.1,
                    "Express support for the other person's decision": 0.08
                }
            },
            "show_enthusiasm": {
                "description": "Проявить энтузиазм в общении",
                "author_delta": {
                    "Express genuine excitement to a person": 0.1,
                    "Maintain a friendly and approachable tone": 0.08
                },
                "target_delta": {
                    "Express genuine excitement to a person": 0.08,
                    "Maintain a friendly and approachable tone": 0.08
                }
            }
        }
    },

    "passive_rivalry": {
        "name": "Незримое соперничество",
        "description": "Конкурентные отношения с взаимным неуважением",
        "participant_roles": ["rival_a", "rival_b"],
        "conditions": {
            "rival_a_to_rival_b": [
                ("Express a polite disagreement with the interlocutor", 0.15),
                ("Stand by one's opinion", 0.15),
                ("Behave rudely or disrespectfully", 0.1)
            ],
            "rival_b_to_rival_a": [
                ("Express a polite disagreement with the interlocutor", 0.15),
                ("Stand by one's opinion", 0.15),
                ("Behave rudely or disrespectfully", 0.1)
            ]
        },
        "target_state": {
            "rival_a": {
                "Express a polite disagreement with the interlocutor": 0.25,
                "Stand by one's opinion": 0.25,
                "Help a person restore their confidence": 0.2,
                "Behave rudely or disrespectfully": 0.15
            },
            "rival_b": {
                "Express a polite disagreement with the interlocutor": 0.25,
                "Stand by one's opinion": 0.25,
                "Help a person restore their confidence": 0.2,
                "Behave rudely or disrespectfully": 0.15
            }
        },
        "actions": {
            "constructive_challenge": {
                "description": "Нетактично оспорить, оскорбить",
                "author_delta": {
                    "Disagree in a rude or aggressive manner": 0.1,
                    "Stand by one's opinion": 0.08,
                    "Help a person restore their confidence": 0.06
                },
                "target_delta": {
                    "Stand by one's opinion": 0.1,
                    "Express a polite disagreement with the interlocutor": 0.08,
                    "Behave rudely or disrespectfully": 0.05
                }
            },
            "competitive_demonstration": {
                "description": "Продемонстрировать компетентность",
                "author_delta": {
                    "Help a person restore their confidence": 0.08,
                    "Acknowledge a person's work": 0.08
                },
                "target_delta": {
                    "Express a polite disagreement with the interlocutor": 0.08,
                    "Stand by one's opinion": 0.06
                }
            },
            "respectful_acknowledgment": {
                "description": "Признать достижения соперника",
                "author_delta": {
                    "Display respect for the interlocutor's ideas": 0.06,
                    "Give a sincere compliment to the interlocutor": 0.05
                },
                "target_delta": {
                    "Express respect for the other person": 0.06,
                    "Help a person restore their confidence": 0.05
                }
            }
        }
    },

    "mentorship": {
        "name": "Наставник-Ученик",
        "description": "Асимметричные отношения наставничества",
        "participant_roles": ["mentor", "mentee"],
        "conditions": {
            "mentee_to_mentor": [
                ("Display respect for the interlocutor's ideas", 0.2),
                ("Ask for advice", 0.15),
                ("Demonstrate trust in a person", 0.15)
            ],
            "mentor_to_mentee": [
                ("Accept responsibility for an action", 0.2),
                ("Express support for the other person's decision", 0.2),
                ("Inspire a person in something", 0.1)
            ]
        },
        "target_state": {
            "mentee": {
                "Ask for advice": 0.3,
                "Help a person restore their confidence": 0.25,
                "Display respect for the interlocutor's ideas": 0.25,
                "Demonstrate trust in a person": 0.3
            },
            "mentor": {
                "Accept responsibility for an action": 0.3,
                "Express support for the other person's decision": 0.3,
                "Acknowledge a person's work": 0.2,
                "Inspire a person in something": 0.2
            }
        },
        "actions": {
            "ask_advice": {
                "description": "Спросить совета (ученик)",
                "author_delta": {
                    "Display respect for the interlocutor's ideas": 0.1,
                    "Ask for advice": 0.1,
                    "Demonstrate trust in a person": 0.08
                },
                "target_delta": {
                    "Accept responsibility for an action": 0.1,
                    "Express support for the other person's decision": 0.1
                }
            },
            "acknowledge_expertise": {
                "description": "Признать опыт (ученик)",
                "author_delta": {
                    "Display respect for the interlocutor's ideas": 0.1,
                    "Demonstrate trust in a person": 0.1
                },
                "target_delta": {
                    "Acknowledge a person's work": 0.08,
                    "Inspire a person in something": 0.06
                }
            },
            "give_guidance": {
                "description": "Дать руководство (наставник)",
                "author_delta": {
                    "Offer mentorship to a person": 0.12,
                    "Express support for the other person's decision": 0.12,
                    "Inspire a person in something": 0.08
                },
                "target_delta": {
                    "Demonstrate trust in a person": 0.12,
                    "Help a person restore their confidence": 0.1,
                    "Ask for advice": 0.08
                }
            },
            "encourage_growth": {
                "description": "Поощрить развитие (наставник)",
                "author_delta": {
                    "Express support for the other person's decision": 0.1,
                    "Inspire a person in something": 0.08
                },
                "target_delta": {
                    "Help a person restore their confidence": 0.1,
                    "Express curiosity about something": 0.1
                }
            }
        }
    },

    "joint_mockery": {
        "name": "Совместное высмеивание",
        "description": "Связь через общий юмор над третьим объектом",
        "participant_roles": ["initiator", "participant"],
        "conditions": {
            "initiator_to_participant": [
                ("Use humor in a conversation", 0.15),
                ("Share positive emotions with the interlocutor", 0.15),
                ("Express support for the other person's decision", 0.1)
            ],
            "participant_to_initiator": [
                ("Use humor in a conversation", 0.15),
                ("Maintain a friendly and approachable tone", 0.15)
            ]
        },
        "target_state": {
            "initiator": {
                "Use humor in a conversation": 0.3,
                "Express support for the other person's decision": 0.25,
                "Maintain a friendly and approachable tone": 0.2,
                "Share positive emotions with the interlocutor": 0.25
            },
            "participant": {
                "Use humor in a conversation": 0.3,
                "Express support for the other person's decision": 0.25,
                "Maintain a friendly and approachable tone": 0.2,
                "Share positive emotions with the interlocutor": 0.2
            }
        },
        "actions": {
            "initiate_mockery": {
                "description": "Начать высмеивание третьего объекта",
                "author_delta": {
                    "Use humor in a conversation": 0.1,
                    "Share positive emotions with the interlocutor": 0.1
                },
                "target_delta": {
                    "Use humor in a conversation": 0.08,
                    "Maintain a friendly and approachable tone": 0.06
                }
            },
            "join_mockery": {
                "description": "Присоединиться к высмеиванию",
                "author_delta": {
                    "Use humor in a conversation": 0.12,
                    "Express support for the other person's decision": 0.1,
                    "Share positive emotions with the interlocutor": 0.08
                },
                "target_delta": {
                    "Use humor in a conversation": 0.1,
                    "Express support for the other person's decision": 0.1,
                    "Maintain a friendly and approachable tone": 0.06
                }
            },
            "build_connection": {
                "description": "Укрепить связь через юмор",
                "author_delta": {
                    "Maintain a friendly and approachable tone": 0.08,
                    "Express support for the other person's decision": 0.08
                },
                "target_delta": {
                    "Maintain a friendly and approachable tone": 0.08,
                    "Express support for the other person's decision": 0.08
                }
            }
        }
    },

    "direct_mockery": {
        "name": "Прямое высмеивание",
        "description": "Агрессивное высмеивание с доминированием",
        "participant_roles": ["mocker", "victim"],
        "conditions": {
            "mocker_to_victim": [
                ("Criticize or ignore a person's achievements", 0.25),
                ("Behave rudely or disrespectfully", 0.2),
                ("Undermine a person's confidence", 0.15)
            ],
            "victim_to_mocker": [
                ("Disagree in a rude or aggressive manner", 0.15),
                ("Show distrust or skepticism", 0.1)
            ]
        },
        "target_state": {
            "mocker": {
                "Criticize or ignore a person's achievements": 0.3,
                "Behave rudely or disrespectfully": 0.25,
                "Undermine a person's confidence": 0.2,
                "Help a person restore their confidence": 0.2
            },
            "victim": {
                "Show distrust or skepticism": 0.25,
                "Disagree in a rude or aggressive manner": 0.25,
                "Behave rudely or disrespectfully": 0.15
            }
        },
        "actions": {
            "direct_insult": {
                "description": "Прямое оскорбление (агрессор)",
                "author_delta": {
                    "Criticize or belittle a person": 0.12,
                    "Behave rudely or disrespectfully": 0.1,
                    "Undermine a person's confidence": 0.08
                },
                "target_delta": {
                    "Show distrust or skepticism": 0.1,
                    "Challenge a person's thoughts": 0.1,
                }
            },
            "sarcastic_comment": {
                "description": "Саркастическое замечание (агрессор)",
                "author_delta": {
                    "Criticize or ignore a person's achievements": 0.1,
                    "Behave rudely or disrespectfully": 0.1,
                    "Help a person restore their confidence": 0.06
                },
                "target_delta": {
                    "Disagree in a rude or aggressive manner": 0.08,
                    "Show distrust or skepticism": 0.06
                }
            },
            "defensive_response": {
                "description": "Защитная реакция (жертва)",
                "author_delta": {
                    "Disagree in a rude or aggressive manner": 0.1
                },
                "target_delta": {
                    "Criticize or ignore a person's achievements": 0.05,
                    "Behave rudely or disrespectfully": 0.05
                }
            },
            "counter_attack": {
                "description": "Ответная атака (жертва)",
                "author_delta": {
                    "Behave rudely or disrespectfully": 0.08,
                    "Disagree in a rude or aggressive manner": 0.08,
                },
                "target_delta": {
                    "Criticize or belittle a person": 0.08,
                    "Behave rudely or disrespectfully": 0.08
                }
            }
        }
    },

    "group_bullying": {
        "name": "Групповая травля",
        "description": "Систематическое подавление одного участника группой",
        "participant_roles": ["aggressor", "victim"],
        "conditions": {
            "aggressor_to_victim": [
                ("Criticize or belittle a person", 0.25),
                ("Behave rudely or disrespectfully", 0.2),
                ("Refuse to offer help or show indifference", -0.15)
            ],
            "victim_to_aggressor": [
                ("Show distrust or skepticism", 0.25),
                ("Challenge a person's thoughts", 0.2)
            ]
        },
        "target_state": {
            "aggressor": {
                "Criticize or belittle a person": 0.3,
                "Behave rudely or disrespectfully": 0.25,
                "Undermine a person's confidence": 0.2,
                "Express support for the other person's decision": -0.25
            },
            "victim": {
                "Show distrust or skepticism": 0.35,
                "Challenge a person's thoughts": 0.3,
                "Express support for the other person's decision": -0.3
            }
        },
        "actions": {
            "initiate_mobbing": {
                "description": "Создать повод для травли (агрессор)",
                "author_delta": {
                    "Criticize or belittle a person": 0.12,
                    "Behave rudely or disrespectfully": 0.1,
                    "Undermine a person's confidence": 0.08
                },
                "target_delta": {
                    "Show distrust or skepticism": 0.12,
                    "Challenge a person's thoughts": 0.1
                }
            },
            "public_humiliation": {
                "description": "Публичное унижение (агрессор)",
                "author_delta": {
                    "Criticize or belittle a person": 0.15,
                    "Behave rudely or disrespectfully": 0.12,
                    "Undermine a person's confidence": 0.08
                },
                "target_delta": {
                    "Show distrust or skepticism": 0.15,
                    "Challenge a person's thoughts": 0.1
                }
            },
            "social_exclusion": {
                "description": "Социальная изоляция (агрессор)",
                "author_delta": {
                    "Refuse to offer help or show indifference": -0.1,
                    "Behave rudely or disrespectfully": 0.08
                },
                "target_delta": {
                    "Show distrust or skepticism": 0.12,
                    "Express support for the other person's decision": -0.12,
                    "Challenge a person's thoughts": 0.08
                }
            },
            "defensive_retreat": {
                "description": "Попытка уйти от конфликта (жертва)",
                "author_delta": {
                    "Challenge a person's thoughts": 0.12,
                    "Express support for the other person's decision": -0.08
                },
                "target_delta": {
                    "Criticize or belittle a person": 0.03,
                    "Behave rudely or disrespectfully": 0.03
                }
            },
            "plead_for_mercy": {
                "description": "Попытка урезонить (жертва)",
                "author_delta": {
                    "Show distrust or skepticism": 0.12,
                    "Challenge a person's thoughts": 0.08
                },
                "target_delta": {
                    "Criticize or belittle a person": 0.08,
                    "Behave rudely or disrespectfully": 0.06
                }
            }
        }
    },

    "moral_leadership": {
        "name": "Моральное лидерство",
        "description": "Лидер направляет группу через авторитет и заботу",
        "participant_roles": ["leader", "follower"],
        "conditions": {
            "leader_to_follower": [
                ("Accept responsibility for an action", 0.25),
                ("Express support for the other person's decision", 0.2),
                ("Inspire a person in something", 0.15)
            ],
            "follower_to_leader": [
                ("Demonstrate trust in a person", 0.25),
                ("Display respect for the interlocutor's ideas", 0.2),
                ("Show loyalty to a person", 0.15)
            ]
        },
        "target_state": {
            "leader": {
                "Accept responsibility for an action": 0.35,
                "Help a person restore their confidence": 0.3,
                "Inspire a person in something": 0.3,
                "Express support for the other person's decision": 0.3
            },
            "follower": {
                "Demonstrate trust in a person": 0.35,
                "Display respect for the interlocutor's ideas": 0.3,
                "Show loyalty to a person": 0.3,
                "Help a person restore their confidence": 0.25
            }
        },
        "actions": {
            "set_shared_goal": {
                "description": "Определить общую цель (лидер)",
                "author_delta": {
                    "Accept responsibility for an action": 0.12,
                    "Inspire a person in something": 0.1,
                    "Help a person restore their confidence": 0.1
                },
                "target_delta": {
                    "Demonstrate trust in a person": 0.12,
                    "Display respect for the interlocutor's ideas": 0.08,
                    "Help a person restore their confidence": 0.08
                }
            },
            "empower_member": {
                "description": "Делегировать ответственность (лидер)",
                "author_delta": {
                    "Express support for the other person's decision": 0.12,
                    "Accept responsibility for an action": 0.1,
                    "Inspire a person in something": 0.08
                },
                "target_delta": {
                    "Help a person restore their confidence": 0.1,
                    "Demonstrate trust in a person": 0.1,
                    "Show loyalty to a person": 0.08
                }
            },
            "moral_guidance": {
                "description": "Дать моральные ориентиры (лидер)",
                "author_delta": {
                    "Accept responsibility for an action": 0.1,
                    "Inspire a person in something": 0.1,
                    "Express support for the other person's decision": 0.1
                },
                "target_delta": {
                    "Display respect for the interlocutor's ideas": 0.12,
                    "Demonstrate trust in a person": 0.1,
                    "Show loyalty to a person": 0.08
                }
            },
            "defend_leader": {
                "description": "Защитить лидера (последователь)",
                "author_delta": {
                    "Show loyalty to a person": 0.12,
                    "Display respect for the interlocutor's ideas": 0.1
                },
                "target_delta": {
                    "Express support for the other person's decision": 0.1,
                    "Help a person restore their confidence": 0.08
                }
            },
            "express_loyalty": {
                "description": "Выразить лояльность (последователь)",
                "author_delta": {
                    "Show loyalty to a person": 0.1,
                    "Demonstrate trust in a person": 0.1,
                    "Display respect for the interlocutor's ideas": 0.08
                },
                "target_delta": {
                    "Inspire a person in something": 0.1,
                    "Express support for the other person's decision": 0.1
                }
            }
        }
    },
}
