CHECK FUNCTION Product.__init__
    PARAM price TYPE float
END
CHECK FUNCTION Order.add_item
    PARAM quantity TYPE int
END
CHECK FUNCTION Order.apply_discount
    PARAM percentage TYPE float
    RETURN TYPE float
END
CHECK FUNCTION Order.calculate_tax
    PARAM tax_rate TYPE float
    RETURN TYPE float
END
CHECK FUNCTION OrderService.process_order
    CALL calculate_tax ARG 1 TYPE float
END
CHECK FUNCTION calculate_bulk_price
    VARIABLE total TYPE int
    RETURN TYPE float
END
CHECK FUNCTION main
    CALL Product ARG 3 TYPE float
    CALL process_order ARG 2 TYPE float
END
