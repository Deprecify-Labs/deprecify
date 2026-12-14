from huggingface_hub import HfApi, update_repo_visibility

api = HfApi()
api.update_repo_visibility("user/model", True)
update_repo_visibility("user/data", private=False, repo_type="dataset")
