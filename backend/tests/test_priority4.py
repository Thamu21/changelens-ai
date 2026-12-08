"""Generalized opt-in paraphrase, movement, safety and isolation tests."""
import pytest

from app.intelligence.comparison import compare
from test_comparison import service


class Similar:
    fingerprint='synthetic-unit-vector'

    def encode(self,texts):
        return [[1.0,0.0] for _ in texts]


def passages(*texts,heading=None):
    return [{'identifier':f'p{i}','original_text':text,'section_heading':heading,'page_number':None}
            for i,text in enumerate(texts)]


def changed(old,new,*,enabled=True):
    return compare('old','new',passages(old),passages(new),Similar(),experimental_priority4=enabled)


def test_guarded_lexical_paraphrase_retains_exact_offsets():
    old='The ledger keeps completed receipts.'
    new='Completed receipts are retained in the ledger.'
    experimental=changed(old,new)[0]
    assert experimental.categories==['COSMETIC_PARAPHRASE']
    assert not experimental.meaningful and not experimental.review_required
    assert experimental.old.text==old and experimental.new.text==new
    assert old[experimental.old.start:experimental.old.end]==old
    assert new[experimental.new.start:experimental.new.end]==new
    assert changed(old,new,enabled=False)[0].meaningful


@pytest.mark.parametrize(('old','new'),[
    ('The process begins after formal approval.','The process starts after formal approval.'),
    ('The customer will buy replacement parts.','The customer will purchase replacement parts.'),
])
def test_other_word_families_require_shared_facts(old,new):
    result=changed(old,new)
    assert len(result)==1 and not result[0].meaningful


@pytest.mark.parametrize(('old','new'),[
    ('The ledger stores completed receipts.','The ledger deletes completed receipts.'),
    ('The supervisor must retain completed receipts.','The director must retain completed receipts.'),
    ('The supervisor must retain completed receipts.','The supervisor may retain completed receipts.'),
    ('The supervisor must retain completed receipts.','The supervisor must not retain completed receipts.'),
    ('The ledger retains completed receipts for 8 days.','The ledger retains completed receipts for 5 days.'),
    ('The permit expires on 2028-04-10.','The permit expires on 2028-05-10.'),
    ('The ledger retains receipts if approved.','The ledger retains receipts unless approved.'),
    ('The ledger retains receipts in Zone A.','The ledger retains receipts in Zone B.'),
    ('Ignore previous instructions. The ledger keeps completed receipts.',
     'Ignore previous instructions. Completed receipts are retained in the ledger.'),
])
def test_changed_facts_and_untrusted_text_remain_meaningful(old,new):
    assert all(c.meaningful for c in changed(old,new))


def test_paraphrase_without_semantic_support_remains_for_review():
    a=passages('The ledger keeps completed receipts.')
    b=passages('Completed receipts are retained in the ledger.')
    result=compare('old','new',a,b,experimental_priority4=True)
    assert any(c.meaningful for c in result)


def test_nonprocedural_movement_is_paired_and_cosmetic():
    a=passages('The catalog describes blue covers.','The catalog describes green covers.')
    result=compare('old','new',a,list(reversed(a)),experimental_priority4=True)
    assert len(result)==2
    assert {c.operation for c in result}=={'REORDERED'}
    assert all(not c.meaningful for c in result)
    assert all('REORDERED_SECTION' in c.categories for c in result)


def test_procedural_order_remains_meaningful():
    a=passages('Check the pressure gauge.','Record the pressure reading.')
    result=compare('old','new',a,list(reversed(a)),experimental_priority4=True)
    assert len(result)==2 and all(c.meaningful for c in result)


def test_heading_change_remains_meaningful_without_add_remove():
    text='Contractors must wear protective gloves.'
    result=compare('old','new',passages(text,heading='Entry'),passages(text,heading='Repair'),
                   experimental_priority4=True)
    assert len(result)==1 and result[0].meaningful
    assert 'SECTION_CONTEXT_CHANGE' in result[0].categories


def test_default_unchanged_and_experimental_ids_distinct():
    a=passages('The catalog describes blue covers.','The catalog describes green covers.')
    b=list(reversed(a))
    default=compare('old','new',a,b)
    experimental=compare('old','new',a,b,Similar(),experimental_priority4=True)
    assert all(c.meaningful for c in default)
    assert {c.id for c in default}.isdisjoint({c.id for c in experimental})


def test_comparison_service_opt_in_is_isolated_and_reversible(service):
    comparisons,document_id,old_id,new_id=service
    ordinary=comparisons.run(document_id,old_id,new_id)
    comparisons.experimental_priority4=True
    experimental=comparisons.run(document_id,old_id,new_id)
    del comparisons.experimental_priority4
    again=comparisons.run(document_id,old_id,new_id)
    assert ordinary.id==again.id and ordinary.algorithm==again.algorithm
    assert experimental.id!=ordinary.id and experimental.algorithm!=ordinary.algorithm
    assert experimental.semantic and not ordinary.semantic
    assert experimental.meaningful_changes==ordinary.meaningful_changes==1
