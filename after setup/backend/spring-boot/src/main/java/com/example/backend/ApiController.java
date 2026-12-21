package com.example.backend;

import java.util.List;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

// path จริง = /api (context-path) + path ใน @GetMapping
@RestController
public class ApiController {

    private final ItemRepository items;

    public ApiController(ItemRepository items) {
        this.items = items;
    }

    @GetMapping("/health")
    public Map<String, String> health() {
        return Map.of("status", "ok");
    }

    @GetMapping("/items")
    public List<Item> list() {
        return items.findAll();
    }

    @PostMapping("/items")
    public Item create(@RequestBody Item item) {
        return items.save(item);
    }
}
