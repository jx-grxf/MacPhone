import unittest

from bumble.core import AdvertisingData, UUID

from macphone_netsim_bridge import build_advertising


class AdvertisingTest(unittest.TestCase):
    def test_service_uuid_lists_use_matching_ad_types(self):
        short = "0000feaf-0000-1000-8000-00805f9b34fb"
        medium = "12345678"
        long = "18ee2ef5-263d-4559-959f-4f9c429f9d12"
        adv, response, _ = build_advertising(
            {"localName": "Test", "serviceUUIDs": [short, medium, long]}, []
        )
        fields = dict(
            AdvertisingData.from_bytes(adv).ad_structures
            + AdvertisingData.from_bytes(response).ad_structures
        )

        self.assertEqual(
            fields[AdvertisingData.COMPLETE_LIST_OF_16_BIT_SERVICE_CLASS_UUIDS],
            bytes(UUID("FEAF")),
        )
        self.assertEqual(
            fields[AdvertisingData.COMPLETE_LIST_OF_32_BIT_SERVICE_CLASS_UUIDS],
            bytes(UUID(medium)),
        )
        self.assertEqual(
            fields[AdvertisingData.COMPLETE_LIST_OF_128_BIT_SERVICE_CLASS_UUIDS],
            bytes(UUID(long)),
        )

    def test_uuid_lists_split_at_packet_budget_are_incomplete(self):
        uuids = [f"{0x1800 + i:04X}" for i in range(18)]
        adv, response, _ = build_advertising(
            {"localName": "Test", "serviceUUIDs": uuids}, []
        )
        ad_type = AdvertisingData.INCOMPLETE_LIST_OF_16_BIT_SERVICE_CLASS_UUIDS

        self.assertLessEqual(len(adv), 31)
        self.assertLessEqual(len(response), 31)
        adv_list = dict(AdvertisingData.from_bytes(adv).ad_structures)[ad_type]
        response_list = dict(AdvertisingData.from_bytes(response).ad_structures)[ad_type]
        self.assertEqual(adv_list + response_list, b"".join(bytes(UUID(u)) for u in uuids))

    def test_omitted_uuids_are_not_marked_complete(self):
        uuids = [f"18ee2ef{n}-263d-4559-959f-4f9c429f9d12" for n in range(3)]
        adv, response, _ = build_advertising(
            {"localName": "Test", "serviceUUIDs": uuids}, []
        )
        ad_type = AdvertisingData.INCOMPLETE_LIST_OF_128_BIT_SERVICE_CLASS_UUIDS

        self.assertLessEqual(len(adv), 31)
        self.assertLessEqual(len(response), 31)
        adv_list = dict(AdvertisingData.from_bytes(adv).ad_structures)[ad_type]
        response_list = dict(AdvertisingData.from_bytes(response).ad_structures)[ad_type]
        self.assertEqual(adv_list + response_list, b"".join(bytes(UUID(u)) for u in uuids[:2]))


if __name__ == "__main__":
    unittest.main()
