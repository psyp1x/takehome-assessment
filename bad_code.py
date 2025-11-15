#!/usr/bin/env python3

import csv
import logging
import os
from typing import Dict, List, Any

import mock_service

REJECT_DEST_EMAIL = "feed@marketdial.com"


def send_report(db_client: Dict[str, Any], rejects: bool = False) -> bool:
    """
    Generates and sends a report based on database items.

    Args:
        db_client: Dictionary containing client collections
        rejects: If True, send reject report, else finance report

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        if rejects:
            filename = "TC_Reject_Report.csv"
            email = REJECT_DEST_EMAIL
            subject = "tc_topps rejected properties file."
            content_template = "Here is the rejected properties file link: {}"
        else:
            filename = "TC_Finance_Report.csv"
            email = "tc@gmail.com"
            subject = "tc_topps report file."
            content_template = "Here is the Report file link: {}"

        client_collection = db_client.get("client_collection", {})
        tc_topps_data = client_collection.get("tc_topps", {})
        items_sold = tc_topps_data.get("items_sold", [])

        if not items_sold:
            logging.warning("No items sold data found for tc_topps")
            return False

        logging.info(f"Starting tc_topps report generation for {filename}")

        # Transform data
        transformed_items = []
        for item in items_sold:
            sku = item.get("name", "")
            name = mock_service.SKU_MAP.get(sku, sku)  # Use SKU_MAP or fallback to original
            transformed_items.append({
                "name": name,
                "price": item.get("price", ""),
                "quantity_sold": item.get("quantity_sold", "")
            })

        # Write to CSV
        filepath = os.path.join('/tmp', filename)
        with open(filepath, "w", newline="") as csvfile:
            fieldnames = ["name", "price", "quantity_sold"]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(transformed_items)

        # Get report link and send email
        link = mock_service.get_report_link(filename=filename)
        content = content_template.format(link)

        result = mock_service.email_file_link(
            dest_email=email,
            subject=subject,
            mail_content_text=content
        )

        if result:
            logging.info(f"Successfully sent tc_topps report: {filename}")
            return True
        else:
            logging.error(f"Failed to send tc_topps report: {filename}")
            return False

    except Exception as e:
        logging.error(f"Error in send_report: {e}")
        return False
