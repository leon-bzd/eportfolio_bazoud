<?php

namespace App\Tests\Controller;

use Symfony\Bundle\FrameworkBundle\Test\WebTestCase;

final class CvDownloadTest extends WebTestCase
{
    // Le bouton du CV doit mener au formulaire de téléchargement.
    public function testCvPageLinksToTheDownloadForm(): void
    {
        $client = static::createClient();
        $crawler = $client->request('GET', '/cv');

        self::assertResponseIsSuccessful();
        self::assertSame('/cv/telecharger', parse_url($crawler->selectLink('Télécharger mon CV')->link()->getUri(), PHP_URL_PATH));
    }

    // Une adresse e-mail mal formée doit laisser le formulaire affiché.
    public function testInvalidEmailDoesNotDownloadTheCv(): void
    {
        $client = static::createClient();
        $crawler = $client->request('GET', '/cv/telecharger');

        self::assertResponseIsSuccessful();
        $form = $crawler->selectButton('Télécharger le CV')->form([
            'cv_download[lastName]' => 'Bazoud',
            'cv_download[firstName]' => 'Léon',
            'cv_download[email]' => 'adresse-invalide',
        ]);
        $client->submit($form);

        self::assertResponseIsSuccessful();
        self::assertSelectorExists('form');
        self::assertStringNotContainsString('%PDF-', $client->getResponse()->getContent());
    }

    // Le téléchargement n'est possible qu'avec un formulaire valide et un fichier présent.
    public function testValidFormDownloadsTheProvidedPdfOrReturnsNotFoundWhenMissing(): void
    {
        $client = static::createClient();
        $crawler = $client->request('GET', '/cv/telecharger');

        self::assertResponseIsSuccessful();
        $form = $crawler->selectButton('Télécharger le CV')->form([
            'cv_download[lastName]' => 'Bazoud',
            'cv_download[firstName]' => 'Léon',
            'cv_download[email]' => 'leon@example.com',
        ]);
        $client->submit($form);

        $cvPath = dirname(__DIR__, 2).'/private/CV-Leon-Bazoud.pdf';

        if (is_file($cvPath) && is_readable($cvPath)) {
            self::assertResponseIsSuccessful();
            self::assertSame('application/pdf', $client->getResponse()->headers->get('Content-Type'));
            self::assertStringContainsString('attachment', $client->getResponse()->headers->get('Content-Disposition'));
        } else {
            self::assertResponseStatusCodeSame(404);
        }
    }
}
