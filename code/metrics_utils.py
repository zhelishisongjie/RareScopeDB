import ast
import json
import math

import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, jaccard_score, precision_score, recall_score
from sklearn.preprocessing import MultiLabelBinarizer


NA_OTHER = "NA_OTHER_PHENOTYPE"
NA_NOT = "NA_NOT_PHENOTYPE"


def parse_semicolon_list(value, uppercase=False):
    if pd.isna(value):
        return []
    items = [item.strip() for item in str(value).split(";")]
    items = [item for item in items if item]
    if uppercase:
        items = [item.upper() for item in items]
    return sorted(set(items))


def parse_list(value, uppercase=False):
    if isinstance(value, list):
        items = value
    elif pd.isna(value):
        return []
    else:
        text = str(value).strip()
        try:
            items = ast.literal_eval(text)
        except Exception:
            items = json.loads(text)

    items = [str(item).strip() for item in items if str(item).strip()]
    if uppercase:
        items = [item.upper() for item in items]
    return items


def multilabel_metric_block(prefix, gold_lists, pred_lists):
    mlb = MultiLabelBinarizer()
    mlb.fit(gold_lists + pred_lists)
    y_true = mlb.transform(gold_lists)
    y_pred = mlb.transform(pred_lists)

    intersections = [len(set(gold) & set(pred)) for gold, pred in zip(gold_lists, pred_lists)]
    return {
        f"{prefix}_macro_precision": precision_score(y_true, y_pred, average="samples", zero_division=0),
        f"{prefix}_macro_recall": recall_score(y_true, y_pred, average="samples", zero_division=0),
        f"{prefix}_macro_f1": f1_score(y_true, y_pred, average="samples", zero_division=0),
        f"{prefix}_micro_precision": precision_score(y_true, y_pred, average="micro", zero_division=0),
        f"{prefix}_micro_recall": recall_score(y_true, y_pred, average="micro", zero_division=0),
        f"{prefix}_micro_f1": f1_score(y_true, y_pred, average="micro", zero_division=0),
        f"{prefix}_macro_jaccard": jaccard_score(y_true, y_pred, average="samples", zero_division=0),
        f"{prefix}_exact_set_match_rate": accuracy_score(y_true, y_pred),
        f"{prefix}_any_hit_rate": sum(hit > 0 for hit in intersections) / len(intersections),
    }


def row_multilabel_metrics(prefix, gold_items, pred_items):
    gold_items = sorted(set(gold_items))
    pred_items = sorted(set(pred_items))
    labels = sorted(set(gold_items) | set(pred_items))

    if len(labels) == 1:
        labels.append("__DUMMY_LABEL_FOR_SKLEARN_MULTILABEL__")

    if labels:
        mlb = MultiLabelBinarizer(classes=labels)
        y_true = mlb.fit_transform([gold_items])
        y_pred = mlb.transform([pred_items])
        precision = precision_score(y_true, y_pred, average="samples", zero_division=0)
        recall = recall_score(y_true, y_pred, average="samples", zero_division=0)
        f1 = f1_score(y_true, y_pred, average="samples", zero_division=0)
        jaccard = jaccard_score(y_true, y_pred, average="samples", zero_division=0)
        exact_set_match = accuracy_score(y_true, y_pred)
    else:
        precision = recall = f1 = jaccard = 0
        exact_set_match = 1

    return {
        f"{prefix}_gold_count": len(gold_items),
        f"{prefix}_predicted_count": len(pred_items),
        f"{prefix}_precision": precision,
        f"{prefix}_recall": recall,
        f"{prefix}_f1": f1,
        f"{prefix}_jaccard": jaccard,
        f"{prefix}_exact_set_match": exact_set_match,
        f"{prefix}_any_hit": int(bool(set(gold_items) & set(pred_items))),
        f"gold_{prefix}s": ";".join(gold_items),
        f"predicted_{prefix}s": ";".join(pred_items),
    }


def parse_token_info(value):
    if isinstance(value, list):
        raw_tokens = value
    elif pd.isna(value):
        return []
    else:
        text = str(value).strip()
        try:
            raw_tokens = ast.literal_eval(text)
        except Exception:
            raw_tokens = json.loads(text)

    return [(str(token), float(logprob)) for token, logprob in raw_tokens]


def token_spans(tokens):
    spans = []
    cursor = 0
    for token, logprob in tokens:
        start = cursor
        end = start + len(token)
        spans.append({"token": token, "logprob": logprob, "start": start, "end": end})
        cursor = end
    return spans


def ppl_from_logprobs(logprob_sum, token_count):
    if token_count == 0:
        return math.nan
    return math.exp(-logprob_sum / token_count)


def collect_item_ppl_records(row):
    tokens = parse_token_info(row["token_info"])
    spans = token_spans(tokens)
    output_text = "".join(token for token, _ in tokens)

    records = []
    for item_type, column, field_name in [
        ("phenotype", "answer_phenotypes", '"phenotypes"'),
        ("gene", "answer_genes", '"genes"'),
    ]:
        items = parse_list(row[column])
        cursor = output_text.find(field_name)
        if cursor == -1:
            cursor = 0

        for item_index, item_text in enumerate(items):
            item_start = output_text.find(item_text, cursor)
            match_status = "matched"
            item_logprobs = []
            if item_start == -1:
                match_status = "not_found"
            else:
                item_end = item_start + len(item_text)
                item_logprobs = [
                    span["logprob"]
                    for span in spans
                    if span["end"] > item_start and span["start"] < item_end
                ]
                cursor = item_end

            item_token_count = len(item_logprobs)
            item_logprob_sum = sum(item_logprobs)
            item_mean_nll = -item_logprob_sum / item_token_count if item_token_count else math.nan
            records.append(
                {
                    "disease_id": row.get("disease_id"),
                    "disease_name": row.get("disease_name"),
                    "item_type": item_type,
                    "item_index": item_index,
                    "item_text": item_text,
                    "match_status": match_status,
                    "item_token_count": item_token_count,
                    "item_logprob_sum": item_logprob_sum,
                    "item_mean_nll": item_mean_nll,
                    "item_ppl": ppl_from_logprobs(item_logprob_sum, item_token_count),
                }
            )
    return records


def row_ppl_metric_block(prefix, item_ppl_records):
    matched_records = [
        record
        for record in item_ppl_records
        if record["item_type"] == prefix and record["match_status"] == "matched" and record["item_token_count"] > 0
    ]
    token_count = sum(record["item_token_count"] for record in matched_records)
    logprob_sum = sum(record["item_logprob_sum"] for record in matched_records)
    item_ppls = [record["item_ppl"] for record in matched_records]

    return {
        f"{prefix}_ppl_item_count": len(matched_records),
        f"{prefix}_ppl_token_count": token_count,
        f"{prefix}_ppl_logprob_sum": logprob_sum,
        f"{prefix}_corpus_ppl": ppl_from_logprobs(logprob_sum, token_count),
        f"{prefix}_mean_item_ppl": sum(item_ppls) / len(item_ppls) if item_ppls else math.nan,
    }
