"""Replace only sample-focused text in the approved Scalamandre RSA."""
import sys
import launch_scalamandre_search as s

cfg = s.load_config(s.DEFAULT_CONFIG)
assert cfg['customer_id'] == s.CUSTOMER_ID
cl = s.make_client(cfg)
svc = cl.get_service('GoogleAdsService')
fields = ['id', 'final_urls', 'final_mobile_urls', 'tracking_url_template',
          'final_url_suffix', 'url_custom_parameters',
          'responsive_search_ad.headlines', 'responsive_search_ad.descriptions',
          'responsive_search_ad.path1', 'responsive_search_ad.path2']
q = ('SELECT campaign.id,campaign.name,ad_group.id,ad_group_ad.resource_name,'
     'ad_group_ad.status,' + ','.join('ad_group_ad.ad.' + f for f in fields) +
     " FROM ad_group_ad WHERE campaign.id=24338924341 AND ad_group_ad.status='ENABLED'")
rows = list(svc.search(customer_id=s.CUSTOMER_ID, query=q))
assert len(rows) == 1
r = rows[0]
assert r.campaign.name == s.CAMPAIGN_NAME and r.ad_group.id == s.AD_GROUP_ID
assert r.ad_group_ad.ad.id == 830597632266
old = r.ad_group_ad.ad
rsa = old.responsive_search_ad
replacements = {
    'Fabric Samples Available': 'Shop Fabric for Your Project',
    'Order fabric samples and get personal guidance backed by 20+ years of textile expertise.':
    'Shop Scalamandré fabric for drapery and upholstery, with fair prices and expert guidance.',
}
assert all(sum(x.text == key for x in list(rsa.headlines) + list(rsa.descriptions)) == 1
           for key in replacements)
create = cl.get_type('MutateOperation')
new = create.ad_group_ad_operation.create
new.ad_group = f'customers/{s.CUSTOMER_ID}/adGroups/{s.AD_GROUP_ID}'
new.status = cl.enums.AdGroupAdStatusEnum.ENABLED
new.ad.final_urls.extend(old.final_urls)
new.ad.final_mobile_urls.extend(old.final_mobile_urls)
new.ad.tracking_url_template = old.tracking_url_template
new.ad.final_url_suffix = old.final_url_suffix
new.ad.url_custom_parameters.extend(old.url_custom_parameters)
new.ad.responsive_search_ad.path1 = rsa.path1
new.ad.responsive_search_ad.path2 = rsa.path2
expected = {}
for field, limit in [('headlines', 30), ('descriptions', 90)]:
    expected[field] = []
    for item in getattr(rsa, field):
        x = cl.get_type('AdTextAsset')
        x.text = replacements.get(item.text, item.text)
        x.pinned_field = item.pinned_field
        assert len(x.text) <= limit
        getattr(new.ad.responsive_search_ad, field).append(x)
        expected[field].append(x.text)
pause = cl.get_type('MutateOperation')
pause.ad_group_ad_operation.update.resource_name = r.ad_group_ad.resource_name
pause.ad_group_ad_operation.update.status = cl.enums.AdGroupAdStatusEnum.PAUSED
pause.ad_group_ad_operation.update_mask.paths.append('status')
req = cl.get_type('MutateGoogleAdsRequest')
req.customer_id = s.CUSTOMER_ID
req.mutate_operations.extend([create, pause])
req.partial_failure = False
req.validate_only = True
svc.mutate(request=req)
print('Validation passed')
if '--apply' not in sys.argv:
    print('Dry run only')
    sys.exit(0)
req.validate_only = False
svc.mutate(request=req)
final = list(svc.search(customer_id=s.CUSTOMER_ID, query=q))
assert len(final) == 1
ad = final[0].ad_group_ad.ad
for field in expected:
    assert [x.text for x in getattr(ad.responsive_search_ad, field)] == expected[field]
assert tuple(ad.final_urls) == tuple(old.final_urls)
check = list(svc.search(customer_id=s.CUSTOMER_ID, query=
    'SELECT ad_group_ad.status FROM ad_group_ad WHERE ad_group_ad.ad.id=830597632266 '
    'AND campaign.id=24338924341'))
assert check[0].ad_group_ad.status.name == 'PAUSED'
print('Replacement enabled and verified:', ad.id, '; old ad paused:', old.id)
