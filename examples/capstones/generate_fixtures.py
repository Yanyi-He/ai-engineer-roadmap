"""Deterministic synthetic workflow fixtures; no OCR, model or production-quality claims."""
import argparse
import hashlib
import json
from pathlib import Path

SPLITS = ('train', 'dev', 'test')
INTENTS = ('refund', 'tracking', 'cancel', 'address_change')
TICKETS = (
    ('Please refund order {order}.', 'Where is order {order}?', 'Cancel order {order} please.', 'Update the address for order {order}.'),
    ('I want my money back for {order}.', 'Can you track shipment {order}?', 'I no longer want {order}; stop it.', 'Ship {order} to my new address.'),
    ('Order {order} arrived broken; return my payment.', 'Has parcel {order} reached its destination?',
     'Do not fulfill {order}; withdraw my purchase.', 'The delivery location for {order} is incorrect; please change it.'),
)
INVOICES = (
    'INVOICE {invoice}\nVendor: {vendor}\nCurrency: USD\nSubtotal: {subtotal}\nTax: {tax}\nTotal: {total}',
    'Supplier={vendor}; Invoice reference={invoice}; Amount before tax USD {subtotal}; Tax USD {tax}; Grand total USD {total}',
    'Bill reference | {invoice}\nIssued by | {vendor}\nNet (USD) | {subtotal}\nTax (USD) | {tax}\nPayable (USD) | {total}',
)


def generate():
    inputs, labels = [], []
    for split_index, split in enumerate(SPLITS):
        for vendor_number in range(6):
            vendor = f'Synthetic Vendor {split_index * 6 + vendor_number + 1}'
            for item in range(10):
                identity = f'p3-{split_index}-{vendor_number}-{item}'
                subtotal = 1000 + 137 * vendor_number + 53 * item
                tax = subtotal // 10
                expected = {'invoice_id': f'INV-{split_index}{vendor_number}{item:03d}', 'vendor': vendor,
                            'currency': 'USD', 'subtotal_cents': subtotal, 'tax_cents': tax, 'total_cents': subtotal + tax}
                text = INVOICES[split_index].format(invoice=expected['invoice_id'], vendor=vendor,
                        subtotal=f'{subtotal / 100:.2f}', tax=f'{tax / 100:.2f}', total=f'{(subtotal + tax) / 100:.2f}')
                inputs.append({'id': identity, 'project': 'P3', 'split': split,
                               'source_group': f'vendor-{split_index}-{vendor_number}',
                               'template_group': f'invoice-format-{split_index}', 'input': text})
                labels.append({'id': identity, 'expected': expected})
        for intent_index, intent in enumerate(INTENTS):
            for item in range(40 if split == 'train' else 10):
                identity = f'p4-{split_index}-{intent_index}-{item}'
                order = f'ORD-{10000 + split_index * 1000 + intent_index * 100 + item}'
                inputs.append({'id': identity, 'project': 'P4', 'split': split,
                               'source_group': f'ticket-source-{split_index}-{intent_index}',
                               'template_group': f'ticket-format-{split_index}-{intent_index}',
                               'input': TICKETS[split_index][intent_index].format(order=order)})
                labels.append({'id': identity, 'expected': {'intent': intent}})
    return inputs, labels


def write_fixtures(output: Path):
    output.mkdir(parents=True, exist_ok=True)
    inputs, labels = generate()
    manifest = {'kind': 'public-synthetic-workflow-fixtures', 'version': 1,
                'license': 'MIT', 'limitations': 'Text-only; no OCR, real-user, blind-test or model-quality evidence.',
                'files': {}, 'counts': {}}
    for filename, rows in [('inputs.jsonl', inputs), ('references.jsonl', labels)]:
        content = ''.join(json.dumps(row, ensure_ascii=False, sort_keys=True) + '\n' for row in rows)
        (output / filename).write_text(content, encoding='utf-8')
        manifest['files'][filename] = {'rows': len(rows), 'sha256': hashlib.sha256(content.encode()).hexdigest()}
    for project in ('P3', 'P4'):
        manifest['counts'][project] = {split: sum(r['project'] == project and r['split'] == split for r in inputs) for split in SPLITS}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('artifacts/capstones'))
    print(json.dumps(write_fixtures(parser.parse_args().output), indent=2))
