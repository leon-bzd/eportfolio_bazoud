<?php

namespace App\Controller;

use Symfony\Bundle\FrameworkBundle\Controller\AbstractController;
use Symfony\Component\Form\Extension\Core\Type\EmailType;
use Symfony\Component\Form\Extension\Core\Type\TextType;
use Symfony\Component\Form\FormFactoryInterface;
use Symfony\Component\HttpFoundation\Request;
use Symfony\Component\HttpFoundation\Response;
use Symfony\Component\Routing\Attribute\Route;
use Symfony\Component\Validator\Constraints as Assert;

final class PortailController extends AbstractController
{
    #[Route('/portail', name: 'app_portail')]
    public function index(): Response
    {
        return $this->render('portail/index.html.twig', [
            'controller_name' => 'PortailController',
        ]);
    }

    #[Route('/', name: 'app_home')]
    public function home(): Response
    {
        return $this->render('portail/home.html.twig');
    }

    #[Route('/cv', name: 'app_cv')]
    public function cv(): Response
    {
        return $this->render('portail/cv.html.twig', [
            'title' => 'Mon CV',
        ]);
    }

    // GET affiche le formulaire; POST le valide puis sert le CV sans enregistrer les coordonnées.
    #[Route('/cv/telecharger', name: 'app_cv_download', methods: ['GET', 'POST'])]
    public function downloadCv(Request $request, FormFactoryInterface $formFactory): Response
    {
        // Symfony applique les contraintes serveur et la protection CSRF du formulaire.
        $form = $formFactory->createNamedBuilder('cv_download')
            ->add('lastName', TextType::class, [
                'label' => 'Nom :',
                'constraints' => [new Assert\NotBlank(), new Assert\Length(max: 100)],
                'attr' => ['autocomplete' => 'family-name', 'class' => 'form-control'],
            ])
            ->add('firstName', TextType::class, [
                'label' => 'Prénom :',
                'constraints' => [new Assert\NotBlank(), new Assert\Length(max: 100)],
                'attr' => ['autocomplete' => 'given-name', 'class' => 'form-control'],
            ])
            ->add('email', EmailType::class, [
                'label' => 'Adresse e-mail :',
                'constraints' => [new Assert\NotBlank(), new Assert\Email(), new Assert\Length(max: 180)],
                'attr' => ['autocomplete' => 'email', 'class' => 'form-control'],
            ])
            ->getForm();

        $form->handleRequest($request);

        if ($form->isSubmitted() && $form->isValid()) {
            // Garde le PDF hors de public pour imposer le passage par le formulaire.
            $cvPath = $this->getParameter('kernel.project_dir').'/private/CV-Leon-Bazoud.pdf';

            // Signale clairement qu'il manque le PDF au lieu de renvoyer une réponse vide.
            if (!is_file($cvPath) || !is_readable($cvPath)) {
                throw $this->createNotFoundException('Le fichier du CV est introuvable.');
            }

            return $this->file($cvPath, 'CV-Leon-Bazoud.pdf');
        }

        return $this->render('portail/cv_download.html.twig', [
            'form' => $form->createView(),
        ]);
    }

    #[Route('/portfolio', name: 'app_portfolio')]
    public function portfolio(): Response
    {
        return $this->render('portail/portfolio.html.twig');
    }

    #[Route('/portfolio/ac11-03', name: 'app_portfolio_ac11_03')]
    public function portfolioAc11_03(): Response
    {
        return $this->render('portail/portfolio/ac11-03.html.twig');
    }

    #[Route('/portfolio/ac12-05', name: 'app_portfolio_ac12_05')]
    public function portfolioAc12_05(): Response
    {
        return $this->render('portail/portfolio/ac12-05.html.twig');
    }

    #[Route('/portfolio/ac13-03', name: 'app_portfolio_ac13_03')]
    public function portfolioAc13_03(): Response
    {
        return $this->render('portail/portfolio/ac13-03.html.twig');
    }

    #[Route('/contact', name: 'app_contact')]
    public function contact(): Response
    {
        return $this->render('portail/contact.html.twig');
    }

    #[Route('/more', name: 'app_more')]
    public function more(): Response
    {
        return $this->render('portail/more.html.twig');
    }
}
