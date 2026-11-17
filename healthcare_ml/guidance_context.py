"""Context prompts, not diagnostic rules or a trained emergency detector."""
import re


def has_symptom_context(text: str) -> bool:
    """Conservative input prompt gate; not a medical classifier or completeness test."""
    return bool(re.search(r'\b(pain\w*|ache\w*|hurt\w*|itch\w*|rash\w*|fever\w*|cough\w*|vomit\w*|nause\w*|dizz\w*|bleed\w*|blood|breath\w*|swoll\w*|swell\w*|fatigue|tired|weak\w*|diarr\w*|constipat\w*|headache\w*|numb\w*|tingl\w*|burn\w*|skin|stomach|abdom\w*|chest|throat|urina\w*|sneez\w*|sore|blister\w*|joint\w*|symptom\w*)\b', text.lower()))


def context_for(text: str) -> dict:
    abdominal = bool(re.search(r'\b(abdomin\w*|abdomen|stomach|tummy|belly)\b', text.lower()))
    questions = ['When did the symptoms start?', 'How severe are they, and are they getting worse?',
                 'What other symptoms, medicines or existing conditions should the clinician know about?']
    result = {'topic': 'general', 'questions': questions,
              'message': 'This is a limited research guide, not a diagnosis. Share these details with a qualified clinician. It cannot rule out an emergency.',
              'source_url': None}
    if abdominal:
        result.update(topic='abdominal', source_url='https://www.nhs.uk/symptoms/stomach-ache/',
                      questions=['Where exactly is the abdominal pain?', *questions, 'Is there vomiting, bleeding, a change in bowel movements or possible pregnancy?'],
                      message='Abdominal pain has many possible causes; this description is not enough for a diagnosis. Seek emergency care for sudden severe pain, vomiting blood, black sticky stools, inability to urinate, or difficulty breathing. Worsening or persistent pain and pain during pregnancy need prompt medical assessment. The questions below help you describe symptoms to a clinician; they do not determine that you are safe.')
    return result
