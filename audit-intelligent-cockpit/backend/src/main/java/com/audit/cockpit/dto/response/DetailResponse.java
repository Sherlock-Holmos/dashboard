package com.audit.cockpit.dto.response;

import java.util.List;

public class DetailResponse {
    private String title;
    private List<DetailItemDTO> items;

    public String getTitle() {
        return title;
    }

    public void setTitle(String title) {
        this.title = title;
    }

    public List<DetailItemDTO> getItems() {
        return items;
    }

    public void setItems(List<DetailItemDTO> items) {
        this.items = items;
    }
}
