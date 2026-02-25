from pydoc import doc
import frappe
from frappe.model.document import Document

class demoPO(Document):

    def on_submit(self):

        if self.supplier and not frappe.db.exists("Supplier", self.supplier):
            frappe.get_doc({
                "doctype": "Supplier",
                "supplier_name": self.supplier,
                "supplier_type": "Company"
            }).insert(ignore_permissions=True)
        
        company = frappe.defaults.get_user_default("Company")

        default_wh = frappe.db.get_value(
                "Warehouse",
                {"company": company},
                "name"
        )

        po = frappe.get_doc({
            "doctype": "Purchase Order",
            "supplier": self.supplier,
            "transaction_date": self.date,
            "company": self.company,
            "set_warehouse": default_wh,
            "items": []
        })

        for item in self.items:
            
            if item.item_code and not frappe.db.exists("Item", item.item_code):
                frappe.get_doc({
                    "doctype": "Item",
                    "item_code": item.item_code,
                    "item_name": item.item_name,
                    "item_group": "All Item Groups",
                    "stock_uom": item.uom
                }).insert(ignore_permissions=True)
            
            po.append("items", {
                "item_code": item.item_code,
                "item_name": item.item_name,
                "qty": item.qty,
                "uom": item.uom,
                "schedule_date": item.schedule_date,
                "rate": item.rate,
                "warehouse": default_wh
            })

        po.insert()

        frappe.msgprint(f"Purchase Order {po.name} created successfully")
