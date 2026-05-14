def build_comment_tree(comments):
    comment_map = {}
    tree = []

    for comment in comments:
        comment_map[comment.id] = {
            "id": comment.id,
            "content": comment.content,
            "user_id": comment.user_id,
            "replies": []
        }

    for comment in comments:
        if comment.parent_comment_id:
            parent = comment_map.get(comment.parent_comment_id)
            if parent:
                parent["replies"].append(comment_map[comment.id])
        else:
            tree.append(comment_map[comment.id])

    return tree