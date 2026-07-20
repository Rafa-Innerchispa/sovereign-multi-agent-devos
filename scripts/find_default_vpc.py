import os
from alibabacloud_tea_openapi.models import Config
from alibabacloud_vpc20160428.client import Client as VpcClient
from alibabacloud_vpc20160428.models import DescribeVpcsRequest

access_key_id = os.getenv("ALIBABA_CLOUD_ACCESS_KEY_ID")
access_key_secret = os.getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET")

regions = ["us-east-1", "us-west-1", "eu-west-1", "eu-central-1", "ap-southeast-1"]

for region_id in regions:
    print(f"Scanning region: {region_id}...")
    try:
        vpc_config = Config(
            access_key_id=access_key_id,
            access_key_secret=access_key_secret,
            endpoint=f"vpc.{region_id}.aliyuncs.com",
            region_id=region_id
        )
        vpc_client = VpcClient(vpc_config)
        res = vpc_client.describe_vpcs(DescribeVpcsRequest(region_id=region_id))
        vpcs = res.body.vpcs.vpc
        if vpcs:
            print(f"  SUCCESS! Region {region_id} has {len(vpcs)} VPCs! VPC ID: {vpcs[0].vpc_id}")
            from alibabacloud_vpc20160428.models import DescribeVSwitchesRequest
            vsw_res = vpc_client.describe_vswitches(DescribeVSwitchesRequest(region_id=region_id, vpc_id=vpcs[0].vpc_id))
            vsws = vsw_res.body.vswitches.vswitch
            if vsws:
                print(f"    VSwitch ID: {vsws[0].vswitch_id}")
        else:
            print(f"  No VPCs in {region_id}")
    except Exception as e:
        print(f"  Error in {region_id}: {e}")
