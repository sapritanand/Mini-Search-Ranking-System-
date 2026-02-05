"""Create ground truth from hidden quality signals"""
import json


def create_ground_truth_from_quality(items_file, clicks_file):
    """Use hidden quality signals as ground truth"""
    with open(items_file) as f:
        items = json.load(f)
    with open(clicks_file) as f:
        clicks = json.load(f)

    items_dict = {item["id"]: item for item in items}

    ground_truth = {}
    for click in clicks:
        query = click["query"]
        item_id = click["item_id"]

        # Use hidden relevance signal when present
        relevance = click.get("_relevance")
        if relevance is None:
            item = items_dict.get(item_id, {})
            relevance = item.get("_quality", 0)

        if query not in ground_truth:
            ground_truth[query] = {}

        if item_id in ground_truth[query]:
            ground_truth[query][item_id] = max(ground_truth[query][item_id], relevance)
        else:
            ground_truth[query][item_id] = relevance

    return ground_truth


if __name__ == "__main__":
    gt = create_ground_truth_from_quality("data/items.json", "data/clicks.json")
    with open("data/ground_truth.json", "w") as f:
        json.dump(gt, f)

    avg_items = sum(len(v) for v in gt.values()) / max(1, len(gt))
    print(f"Created ground truth for {len(gt)} queries")
    print(f"Avg items per query: {avg_items:.1f}")
