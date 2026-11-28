# Copyright 2017 Akretion (http://www.akretion.com).
# @author Benoît GUILLOT <benoit.guillot@akretion.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import Command

from odoo.addons.base.tests.common import BaseCommon


class ProductCase(BaseCommon):
    _test_user_groups = None

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # same records as the demo data of the module, which is not loaded in tests
        categ_furniture = cls.env["product.category"].create({"name": "Meuble"})
        categ_living = cls.env["product.category"].create(
            {"name": "Salon", "parent_id": categ_furniture.id}
        )
        categ_chair = cls.env["product.category"].create(
            {"name": "Chaise", "parent_id": categ_living.id}
        )
        color = cls.env["product.attribute"].create({"name": "Color"})
        blue, white = cls.env["product.attribute.value"].create(
            [
                {"name": "blue", "attribute_id": color.id},
                {"name": "white", "attribute_id": color.id},
            ]
        )
        cls.template = cls.env["product.template"].create(
            {
                "name": "Vortex Side Chair",
                "categ_id": categ_chair.id,
                "list_price": 50.99,
                "standard_price": 50.99,
                "type": "consu",
                "attribute_line_ids": [
                    Command.create(
                        {
                            "attribute_id": color.id,
                            "value_ids": [Command.set([white.id, blue.id])],
                        }
                    )
                ],
            }
        )
        variants = cls.template.product_variant_ids
        cls.variant = variants.filtered(lambda v: v.attribute_value_ids == blue)
        cls.variant.default_code = "VORCHAIR-001"
        variants.filtered(
            lambda v: v.attribute_value_ids == white
        ).default_code = "VORCHAIR-002"

    def test_product_shopinvader_categories(self):
        self.assertEqual(len(self.variant.shopinvader_categ_ids), 3)

    def test_variant_attributes(self):
        attr_dict = {"color": "blue"}
        self.assertDictEqual(self.variant.variant_attributes, attr_dict)

    def test_main_product(self):
        variants = self.template.product_variant_ids
        main_variant = variants.filtered(lambda v: v.main)
        self.assertEqual(len(main_variant), 1)
        self.assertNotIn(
            True,
            variants.filtered(lambda x: x.id != main_variant.id).mapped("main"),
        )
        # change order
        main_variant.default_code = "ZZZZZZZ"
        main_variant.name = "ZZZZZZ"
        variants.invalidate_recordset()
        main_variant1 = variants.filtered(lambda v: v.main)
        self.assertNotEqual(main_variant, main_variant1)
        self.assertEqual(len(main_variant1), 1)
        self.assertNotIn(
            True,
            variants.filtered(lambda x: x.id != main_variant1.id).mapped("main"),
        )
