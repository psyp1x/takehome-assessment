#!/usr/bin/env python3

import csv
import logging
import os
from typing import Dict, List, Any, Optional

import mock_service

# Constants
REJECT_DEST_EMAIL = "feed@marketdial.com"
FINANCE_DEST_EMAIL = "tc@gmail.com"
CLIENT_NAME = "tc_topps"
REPORT_DIR = "/tmp"

# Report configurations
REPORT_CONFIGS = {
    True: {  # rejects=True
        "filename": "TC_Reject_Report.csv",
        "email": REJECT_DEST_EMAIL,
        "subject": "tc_topps rejected properties file.",
        "content_template": "Here is the rejected properties file link: {}"
    },
    False: {  # rejects=False
        "filename": "TC_Finance_Report.csv",
        "email": FINANCE_DEST_EMAIL,
        "subject": "tc_topps report file.",
        "content_template": "Here is the Report file link: {}"
    }
}


def get_items_sold_data(db_client: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Extract items_sold data from the database client structure.

    Args:
        db_client: Dictionary containing client collections

    Returns:
        List of items sold data

    Raises:
        ValueError: If data structure is invalid or empty
    """
    try:
        client_collection = db_client.get("client_collection", {})
        tc_topps_data = client_collection.get(CLIENT_NAME, {})
        items_sold = tc_topps_data.get("items_sold", [])

        if not items_sold:
            raise ValueError("No items sold data found for tc_topps")

        return items_sold
    except (KeyError, TypeError) as e:
        raise ValueError(f"Invalid database client structure: {e}")


def transform_items_data(items_sold: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Transform raw items data using SKU mapping.

    Args:
        items_sold: Raw items data from database

    Returns:
        Transformed items with mapped names
    """
    transformed_items = []
    for item in items_sold:
        sku = item.get("name", "")
        name = mock_service.SKU_MAP.get(sku, sku)  # Use SKU_MAP or fallback to original
        transformed_items.append({
            "name": name,
            "price": item.get("price", ""),
            "quantity_sold": item.get("quantity_sold", "")
        })
    return transformed_items


def write_csv_report(transformed_items: List[Dict[str, Any]], filename: str) -> str:
    """
    Write transformed items to CSV file.

    Args:
        transformed_items: Data to write to CSV
        filename: Name of the CSV file

    Returns:
        Full path to the created CSV file
    """
    filepath = os.path.join(REPORT_DIR, filename)
    with open(filepath, "w", newline="") as csvfile:
        fieldnames = ["name", "price", "quantity_sold"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(transformed_items)
    return filepath


def send_report_email(filename: str, config: Dict[str, str]) -> bool:
    """
    Send report email with file link.

    Args:
        filename: Name of the report file
        config: Email configuration dictionary

    Returns:
        True if email sent successfully, False otherwise
    """
    link = mock_service.get_report_link(filename=filename)
    content = config["content_template"].format(link)

    result = mock_service.email_file_link(
        dest_email=config["email"],
        subject=config["subject"],
        mail_content_text=content
    )
    return result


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
        config = REPORT_CONFIGS[rejects]
        filename = config["filename"]

        logging.info(f"Starting tc_topps report generation for {filename}")

        # Extract and validate data
        items_sold = get_items_sold_data(db_client)

        # Transform data
        transformed_items = transform_items_data(items_sold)

        # Write CSV report
        write_csv_report(transformed_items, filename)

        # Send email
        result = send_report_email(filename, config)

        if result:
            logging.info(f"Successfully sent tc_topps report: {filename}")
            return True
        else:
            logging.error(f"Failed to send tc_topps report: {filename}")
            return False

    except ValueError as e:
        logging.warning(f"Data validation error: {e}")
        return False
    except Exception as e:
        logging.error(f"Unexpected error in send_report: {e}")
        return False
