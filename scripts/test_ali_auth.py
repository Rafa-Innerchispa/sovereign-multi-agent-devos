import os
from alibabacloud_tea_openapi.models import Config
from alibabacloud_ecs20140526.client import Client as EcsClient
from alibabacloud_ecs20140526.models import DescribeRegionsRequest

access_key_id = os.getenv("ALIBABA_CLOUD_ACCESS_KEY_ID")
access_key_secret = os.getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET")

config = Config(
    access_key_id=access_key_id,
    access_key_secret=access_key_secret,
    endpoint="ecs.aliyuncs.com"
)
client = EcsClient(config)

print("Querying regions to verify credentials...")
try:
    req = DescribeRegionsRequest()
    res = client.describe_regions(req)
    print("Verification SUCCESS! Regions:")
    for region in res.body.regions.region[:5]:
        print(f"- {region.region_id}: {region.local_name}")
except Exception as e:
    print("Verification FAILED:", e)
