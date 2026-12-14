from huggingface_hub import HfApi, update_repo_settings

api = HfApi()
api.update_repo_settings("user/model", private=True)
update_repo_settings("user/data", private=False, repo_type="dataset")
