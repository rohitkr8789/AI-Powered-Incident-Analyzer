package com.example.demo.controller;


import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.example.demo.dto.IncidentRequest;
import com.example.demo.service.AIService;

import lombok.RequiredArgsConstructor;

@RestController
@RequestMapping("/incident")
@RequiredArgsConstructor
public class IncidentController {

    private final AIService aiService;

    @PostMapping("/analyze")
    public String analyzeIncident(
            @RequestBody IncidentRequest request
    ) {

        return aiService.analyzeIncident(request);
    }
}
