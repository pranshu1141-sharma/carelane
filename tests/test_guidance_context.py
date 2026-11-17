from healthcare_ml.guidance_context import context_for, has_symptom_context


def test_abdominal_spelling_and_context_questions():
    result = context_for('my abdomin is paining')
    assert result['topic'] == 'abdominal'
    assert len(result['questions']) >= 3
    assert result['source_url'].startswith('https://www.nhs.uk/')
    assert 'diagnosis' in result['message']


def test_unknown_text_is_not_given_disease_advice():
    result = context_for('my spaceship is purple')
    assert result['topic'] == 'general'
    assert 'medicine' not in result
    assert result['questions']
    assert not has_symptom_context('My car engine is making a strange noise')
    assert has_symptom_context('my abdomin is paining')
    assert has_symptom_context('My skin has itchy red patches')
